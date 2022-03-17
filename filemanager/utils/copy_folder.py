import os
import shutil
import subprocess

from django.core.files import File as DjangoFile

from chakra_backend.settings import PERSONAL_ROOT
from filemanager.models import File, Folder
from generator.constants import JOSH_USER_FOLDER
from filemanager.utils.file import create_file
from filemanager.utils.sanitize_filename import sanitize


def shift_single_folder(folder_path, parent_folder_path, is_website_uploadable=False):
    os.listdir(folder_path)

    # Let's get the parent folder

    parent_folder = None

    for path in parent_folder_path.split('/'):
        parent_folder = Folder.objects.get(
            folder_name=path, parent=parent_folder)

    folder_name = sanitize(folder_path.split('/')[-1])
    new_folder = Folder.objects.create(
        folder_name=folder_name, parent=parent_folder, is_website_uploadable=is_website_uploadable)

    # Create every file in the folder_path in this new_folder

    for file_or_dir in os.listdir(folder_path):
        sanitized_name = sanitize(file_or_dir)
        if os.path.isfile(os.path.join(folder_path, file_or_dir)) and not os.path.exists(os.path.join(new_folder.path, sanitized_name)):
            file_obj = create_file(new_folder, sanitized_name)
            shutil.copy(os.path.join(folder_path, file_or_dir), os.path.join(
                PERSONAL_ROOT, os.path.join(new_folder.get_path(), sanitized_name)))

        elif os.path.isdir(os.path.join(folder_path, file_or_dir)) and not os.path.exists(os.path.join(new_folder.path, sanitized_name)):
            shift_single_folder(os.path.join(
                folder_path, file_or_dir), new_folder.relative_path, is_website_uploadable=is_website_uploadable)
