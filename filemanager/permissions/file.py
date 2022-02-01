import os

from chakra_auth.constants import JOSH_USER
from filemanager.constants import CSV, DOCX, PDF, WEBSITE_UPLOADABLE_FILES, XLSX
from filemanager.models.file import File
from filemanager.utils.check_mime_type import (
    is_csv_file, 
    is_xlsx_file,
    has_mime_type
)
from filemanager.constants import DOCX_MIME, PDF_MIME
from rest_framework import permissions


class HasFileOwnerPermission(permissions.IsAuthenticated):
    def has_object_permission(self, request, view, obj):
        """
          Checks if the user is the owner of the file
        """

        user = request.user
        if user is None:
            return False
        if user.is_chakra_admin:
            return True
        persons = obj.permissions.filter(
            role=JOSH_USER).values_list('user', flat=True).distinct()
        if user.id in persons:
            return True
        folder = obj.folder
        while folder:
            persons = folder.permissions.filter(
                role=JOSH_USER).values_list('user', flat=True).distinct()
            if user.id in persons:
                return True
            folder = folder.parent
        return False


class HasFileUploadPermission(permissions.IsAuthenticated):
    def has_object_permission(self, request, view, file, folder):
        """
        Checks if the file is uploadable or not in given folder
        """
        if folder.is_website_uploadable:
            return True
        if(isinstance(file,File)):
            file_name = file.file_name
        else:
            file_name = file.get('file_name')
        extension = os.path.splitext(file_name)[-1]
        if not extension in WEBSITE_UPLOADABLE_FILES:
            return False
        if extension == PDF:
            return has_mime_type(file, PDF_MIME)
        if extension == CSV:
            return is_csv_file(file)
        if extension == XLSX:
            return is_xlsx_file(file)
        if extension == DOCX:
            return has_mime_type(file, DOCX_MIME)
        return False
