import os

from filemanager.models import File
from filemanager.utils.sanitize_filename import sanitize


def create_file(parent_folder, file_name, override=True):
    filename = sanitize(file_name)
    path = os.path.join(parent_folder.get_path(), filename)
    new_file = File(file_name=filename, folder=parent_folder)
    new_file.upload.name = str(path)
    if override is True:
        new_file.save(overide=override)
    else:
        new_file.save()
    return new_file
