import os

from pathlib import Path

from chakra_backend.settings import PERSONAL_ROOT
from filemanager.models import Folder


def create_new_node(folder_name, parent_folder_path):
    """
    Create a new Node in the website. Both in XML and HTML folders
    :param: folder_name (str): name of the folder
    :param: parent_folder (Folder): complete relative path to the parent folder in which the new folder is to be created
    :return: folders created in XML and HTML folders 
    """

    # First we create the node in XML Folder
    xml_folder = Folder.objects.get(folder_name='XML')
    html_folder = Folder.objects.get(folder_name='HTML')

    parent_folder_xml = None
    parent_folder_html = None

    for path in parent_folder_path.split('/'):
        if parent_folder_xml is None:
            parent_folder_xml = Folder.objects.get(
                folder_name=path, parent=xml_folder)
            parent_folder_html = Folder.objects.get(
                folder_name=path, parent=html_folder)
            continue
        parent_folder_xml = Folder.objects.get(
            folder_name=path, parent=parent_folder_xml)
        parent_folder_html = Folder.objects.get(
            folder_name=path, parent=parent_folder_html)

    # Now we have the two correct parent folders inside HTML and XML

    folder_xml, _ = Folder.objects.get_or_create(
        folder_name=folder_name, parent=parent_folder_xml)
    folder_html, _ = Folder.objects.get_or_create(
        folder_name=folder_name, parent=parent_folder_html)

    # Create assets folders inside them
    assets_path_xml = os.path.join(os.path.join(PERSONAL_ROOT, folder_xml.relative_path), "assets")
    os.makedirs(Path(assets_path_xml))

    assets_path_html = os.path.join(os.path.join(PERSONAL_ROOT, folder_html.relative_path), "assets")
    os.makedirs(Path(assets_path_html))

    #Create a static folder inside ONLY HTML folder.
    static_path_html = os.path.join(os.path.join(PERSONAL_ROOT, folder_html.relative_path), f"{folder_name} static")
    static_folder, _ = Folder.objects.get_or_create(folder_name=f"{folder_name} static", parent=folder_html, is_website_uploadable=False)

    return folder_xml, folder_html
