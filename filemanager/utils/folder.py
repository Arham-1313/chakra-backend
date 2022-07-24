import os

from django.conf import settings
from filemanager.models import Folder
from generator.constants import HINDI_FOLDER


def create_folder(parent_folder, folder_name):
    new_folder = Folder(folder_name=folder_name,
                        parent=parent_folder)
    new_folder.is_website_uploadable = parent_folder.is_website_uploadable
    new_folder.save(overide=True)
    return new_folder


def folder_is_hindi(folder):

    while folder.parent != None and folder.folder_name != HINDI_FOLDER:
        folder = folder.parent

    return (folder.folder_name == HINDI_FOLDER)


def get_folder_from_path(path, is_hindi=False):
    # set is_hindi as true only when you want to get hindi folder from corresponsing xml folder
    path = path.replace(settings.PERSONAL_ROOT, "")
    pathArr = path.split("/")
    while "" in pathArr:
        pathArr.remove("")
    if is_hindi:
        pathArr.insert(1, HINDI_FOLDER)
    parent = None
    folder = None
    for folder_name in pathArr:
        parent = folder
        folder = Folder.objects.get(parent=parent, folder_name=folder_name)
    return folder
