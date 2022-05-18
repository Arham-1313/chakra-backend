import os

from django.conf import settings
from filemanager.models import Folder


def create_folder(parent_folder, folder_name):
    new_folder = Folder(folder_name=folder_name,
                        parent=parent_folder)
    new_folder.is_website_uploadable = parent_folder.is_website_uploadable
    new_folder.save(overide=True)
    return new_folder


def get_folder_from_path(path):
    path = path.replace(settings.PERSONAL_ROOT, "")
    pathArr = path.split("/")
    while "" in pathArr:
        pathArr.remove("")
    parent = None
    folder = None
    for folder_name in pathArr:
        parent = folder
        try:
            folder = Folder.objects.get(parent=parent, folder_name=folder_name)
        except Folder.DoesNotExist:
            return None
    return folder
