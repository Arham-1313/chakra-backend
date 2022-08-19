from celery import shared_task
from django.core.cache import cache
from generator.models import XMLPage
from filemanager.models import Folder
from django.db.models import Q
from chakra_auth.models import ChakraUser
from time import sleep
import ast
import json

# TODO: Refactor circular imports by removing scoped imports


@shared_task
def publish_for_a_folder(folder_pk, level, all_pages=True, include_draft=False, **kwargs):

    help_publish_folder(folder_pk=folder_pk, level=level,
                        all_pages=all_pages, include_draft=include_draft, **kwargs)


@shared_task
def write_xml_hindi(page_data: dict, path: str, page_pk: str):
    from generator.utils.write_xml import write_xml
    write_xml(page_data, path, is_hindi=True)
    cache.delete(page_pk)


@shared_task
def create_hindi_menu(instance, **kwargs):
    from generator.models import Menu
    from generator.models.menu import build_hindi_menu

    menuList = ast.literal_eval(instance.get('menu'))
    hindi_folder = Folder.objects.get(id=kwargs.get('hindi_folder'))
    qs = Menu.objects.filter(folder=hindi_folder)
    if not qs.exists():
        hindiMenu = json.dumps(build_hindi_menu(menuList))
        cache.delete(hindi_folder.id)
        Menu.objects.create(menu=str(hindiMenu), folder=hindi_folder)


def help_publish_folder(folder_pk, level, all_pages=True, include_draft=False, **kwargs):

    folder = Folder.objects.get(id=folder_pk)
    pages_to_publish = XMLPage.objects.filter(
        Q(file__in=folder.files.all()) | Q(draft_file__in=folder.files.all()))

    for page in pages_to_publish:
        print(page)
        success = False
        message = ""
        if include_draft:
            if page.draft_file is not None:
                success, message = page.publish(republish=False)
            elif page.file:
                success, message = page.publish(republish=True)
        elif page.file:
            success, message = page.publish(republish=True)

        # if page.file is not None:
        #     success, message = page.publish(republish=True)
        # elif include_draft:
        #     if page.draft_file is not None:
        #         success, message = page.publish(republish=False)
        #     else:
        #         continue
        if success:
            print("Published ", page)
        else:
            print("Failed", page)

    for f in folder.folders.all():
        help_publish_folder(f.pk, level+1, all_pages, include_draft)

    if(level == 0):
        folder_id = kwargs['folder_id']
        cache.delete(folder_id)
