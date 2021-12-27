import os

from filemanager.models import Folder


def create_folder(parent_folder, folder_name):
    print('fdsadfsa')
    new_folder = Folder(folder_name=folder_name,
                        parent=parent_folder, overide=True)
    new_folder.save()
    return new_folder
