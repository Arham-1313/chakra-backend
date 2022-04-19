from celery import shared_task
from django.core.cache import cache
from generator.models import Menu, XMLPage
from filemanager.models import Folder, file
from django.db.models import Q
from chakra_auth.models import ChakraUser
from time import sleep


@shared_task
def publish_for_a_folder(folder_pk, level, all_pages=True, include_draft=False, **kwargs):

    help_publish_folder(folder_pk=folder_pk, level=level,
                        all_pages=all_pages, include_draft=include_draft, **kwargs)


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
