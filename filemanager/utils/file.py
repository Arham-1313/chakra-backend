import os

from filemanager.models import File


def create_file(parent_folder, file_name):
    path = os.path.join(parent_folder.get_path(), file_name)
    new_file = File(file_name=file_name, folder=parent_folder)
    new_file.upload.name = str(path)
    new_file.save(overide=True)
    return new_file
