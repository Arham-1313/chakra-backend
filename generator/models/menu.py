from django.db import models
from filemanager.models import Folder
from django.db.models.signals import post_save
from generator.utils.transpiler import get_html_path_from_xml_path, generate_html


class Menu(models.Model):
    menu = models.TextField(null=True)
    folder = models.OneToOneField(Folder, on_delete=models.CASCADE)

    class Meta:
        app_label = "generator"

    def __str__(self):
        return f"Menu: {self.folder.folder_name}"


def publish_xml_subfolders(folder):
    """
    This function takes a folder as parameter
    This then calls generate_html for xml files within the subfolder 
    """

    files = folder.files.all()
    for file in files:
        if hasattr(file, 'xml_page'):
            html_path = get_html_path_from_xml_path(file.path)
            generate_html(file.path, html_path, False)

    for sub_folder in folder.folders.all():
        publish_xml_subfolders(sub_folder)


def publish_xml(sender, instance, **kwargs):
    """
    Callback function : Re publishes the XML files with the folders and subfolders
    """

    parent_folder = Folder.objects.get(id=instance.folder.id)
    publish_xml_subfolders(parent_folder)


# post_save.connect(publish_xml, sender=Menu)
