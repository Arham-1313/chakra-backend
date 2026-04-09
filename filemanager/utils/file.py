import os

from django.conf import settings

from filemanager.models import File
from filemanager.utils.folder import get_folder_from_path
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


def get_file_from_path(path):
    path = path.replace(settings.PERSONAL_ROOT, '')
    folder_path = os.path.dirname(path)
    folder = get_folder_from_path(folder_path)
    file_name = os.path.basename(path)
    file = None
    if File.objects.filter(folder=folder, file_name=file_name).exists():
        file = File.objects.get(folder=folder, file_name=file_name)
    return file
