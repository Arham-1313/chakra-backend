import os
import shutil

from hashlib import sha256
from django.core.management.base import BaseCommand, CommandError

from filemanager.models import Folder
from filemanager.utils.file import create_file
from generator.models import Page, XMLPage, Menu
from generator.utils.transpiler import (
    get_html_folder_from_xml_folder,
    generate_html,
)


class Command(BaseCommand):
    """
    Class which implements a django-admin command
    """
    help = "Publish all Pages in a folder (and its subfolders). "
    error_list = list()
    published_list = list()

    def publish(self, xml_page_pk, is_draft=False):

        try:
            xml_page_obj = XMLPage.objects.get(pk=int(xml_page_pk))
        except XMLPage.DoesNotExist:
            self.error_list.append((xml_page_pk, "XMLPage does not exist"))
            return

        try:
            fname = xml_page_obj.draft_file.file_name

            if is_draft:
                fname = xml_page_obj.draft_file.file_name

            html_folder = get_html_folder_from_xml_folder(
                xml_page_obj.get_folder,
            )

            xml_file = None
            if is_draft:
                xml_file = create_file(
                    xml_page_obj.get_folder,
                    file_name=f"{fname.strip('.draft')}"
                )

            html_file = create_file(
                parent_folder=html_folder,
                file_name=f"{fname.replace('.xml', '.html')}",
            )
            generate_html(xml_page_obj.file.path, html_file.path, False)
        except Exception as e:
            self.error_list.append((xml_page_obj, str(e)))

        try:
            page_obj = Page.objects.create(
                file=html_file
            )
            xml_page_obj.page = page_obj
            if is_draft:
                xml_page_obj.file = xml_file
            xml_page_obj.save()

        except Exception as e:
            self.error_list.append((xml_page_obj, str(e)))
            return

        # Transfer Images for that page
        html_node = page_obj.get_folder.path
        xml_node = xml_page_obj.get_folder.path
        html_node_images = html_node + "/assets/"
        xml_node_images = xml_node + "/assets/"

        # Delete existing images in HTML folder for that page
        if os.path.exists(html_node_images):
            for image in os.listdir(html_node_images):
                if image.startswith(sha256(str(xml_page_pk).encode('utf-8')).hexdigest()):
                    source = os.path.join(html_node_images, image)
                    os.remove(source)

        for image in os.listdir(xml_node_images):
            if(image.startswith(sha256(str(xml_page_pk).encode('utf-8')).hexdigest())):
                source = os.path.join(xml_node_images, image)
                destination = os.path.join(html_node_images, image)
                if os.path.isfile(source):
                    shutil.copyfile(source, destination)
        print(f"Published: {str(xml_page_obj)}")
        return

    def add_arguments(self, parser) -> None:
        parser.add_argument("--folder_path", type=str,
                            help="Path to the folder you want to publish. Publishes the Mail folder (excluing Departments/Folders having thier own Menu) when run without this arg")
        parser.add_argument("--all", action="store_true", help="Publish all pages in the folder and descendents")
        parser.add_argument("--include-draft", action="store_true", help="Include draft pages in the publish")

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

        self.publish_for_a_folder(folder, options.get("all", False), options.get("include-draft", False))

        for child_folder in folder.folders.all():
            self.publish_for_a_folder(child_folder, options.get("all", False), options.get("include-draft", False))

        if len(self.error_list) != 0:
            error_str = ""
            for page, err in self.error_list:
                error_str += f"{page}: {err}\n"
            raise CommandError(
                f"The following pages had problems publishing:\n {error_str}")

    def publish_for_a_folder(self, folder, all=False, include_draft=False):

        if not all and Menu.objects.filter(folder=folder).exists():
            return

        for file in folder.files.all():
            print(file)
            if getattr(file, "xml_page", None) is not None:
                self.publish(file.xml_page.pk)

            if include_draft and getattr(file, "draft_xml_page", None) is not None:
                self.publish(file.draft_xml_page.pk, True)

        for f in folder.folders.all():
            self.publish_for_a_folder(f)
