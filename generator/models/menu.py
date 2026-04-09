from django.db import models

from filemanager.models import Folder
from generator.utils.transpiler import generate_html, get_html_path_from_xml_path
from generator.utils.write_xml import get_hindi_link, to_hindi


class Menu(models.Model):
    menu = models.TextField(null=True)
    folder = models.OneToOneField(Folder, on_delete=models.CASCADE, related_name='menu')

    class Meta:
        app_label = 'generator'

    def __str__(self):
        return f'Menu: {self.folder.folder_name}'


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


def build_hindi_menu(menuList: list) -> list:
    hindiMenu = []

    for menuItem in menuList:
        currMenuDict = {}
        for key in menuItem.keys():
            hindiKey = to_hindi(key)
            currMenuDict[hindiKey] = {}
            currMenuDict[hindiKey]['link'] = get_hindi_link(menuItem[key]['link'])

            if menuItem[key].get('hidden', None) is not None:
                currMenuDict[hindiKey]['hidden'] = menuItem[key]['hidden']

            if menuItem[key].get('sub_menu', None) is not None:
                currMenuDict[hindiKey]['sub_menu'] = build_hindi_menu(menuItem[key]['sub_menu'])

        hindiMenu.append(currMenuDict)
    return hindiMenu


# post_save.connect(create_hindi_menu, sender=Menu)
