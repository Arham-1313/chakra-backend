import base64
from django.core.management.base import BaseCommand, CommandError
from django.db.models import Q

from filemanager.models import Folder
from generator.models import XMLPage, Menu
from generator.utils.parse_xml import json_from_file
from generator.utils.write_xml import write_xml


class Command(BaseCommand):
    """
    Class which implements a django-admin command
    """
    help = "Publish all Pages in a folder (and its subfolders). "
    error_list = list()
    published_list = list()

    def add_arguments(self, parser) -> None:
        parser.add_argument("--folder_path", type=str,
                            help="Path to the folder you want to publish. Publishes the Mail folder (excluing Departments/Folders having thier own Menu) when run without this arg")
        parser.add_argument("--all", action="store_true",
                            help="Publish all pages in the folder and descendents")
        parser.add_argument("--include-draft", action="store_true",
                            help="Include draft pages in the publish")

    def handle(self, *args, **options) -> None:
        folder_path = options.get("folder_path", None)
        if folder_path is None:
            folder_path = "XML"

        folder = None
        # Get that folder instance from filemanager.
        for path in folder_path.split("/"):
            try:
                folder = Folder.objects.get(folder_name=path, parent=folder)
            except Folder.DoesNotExist:
                raise CommandError(
                    "The given folder Path does not exist. Maybe you used a trailing slash in your folder path which is not required?")

        self.publish_for_a_folder(folder, options.get(
            "all", False), options.get("include_draft", False))

        if len(self.error_list) != 0:
            error_str = ""
            for page, err in self.error_list:
                error_str += f"{page}: {err}\n"
            raise CommandError(
                f"The following pages had problems publishing:\n {error_str}")

    def publish_for_a_folder(self, folder, all_pages=False, include_draft=False):

        if not all_pages and Menu.objects.filter(folder=folder).exists():
            return

        pages_to_publish = XMLPage.objects.filter(
            Q(file__in=folder.files.all()) | Q(draft_file__in=folder.files.all()))

        for page in pages_to_publish:
            success = False
            message = ""
            xml_path = page.draft_file.path if page.draft_file else page.file.path
            json_data, id = json_from_file(xml_path)
            json_data['children'][1]['children'][1]['menu_json_base64'] = base64.b64encode(
                str(page.get_menu_for_page.menu).encode()
            ).decode()
            write_xml(json_data, xml_path)

            if page.file is not None:
                success, message = page.publish(republish=True)
            elif include_draft:
                if page.draft_file is not None:
                    success, message = page.publish(republish=False)
                else:
                    continue
            if success:
                print("Published ", page)
            else:
                self.error_list.append((page, message))

        for f in folder.folders.all():
            self.publish_for_a_folder(f, all_pages, include_draft)
