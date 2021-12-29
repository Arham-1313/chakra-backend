import os

from filemanager.models import Folder


def create_folder(parent_folder, folder_name):
    new_folder = Folder(folder_name=folder_name,
                        parent=parent_folder)
    new_folder.save(overide=True)
    return new_folder
