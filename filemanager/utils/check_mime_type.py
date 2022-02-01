import csv
import pandas
import subprocess

from filemanager.constants import DOCX_MIME, PDF_MIME
from filemanager.models.file import File


def has_mime_type(fileObj, mime_type: str):
    try:
        if(isinstance(fileObj, File)):
            file = fileObj.upload
            file_path = fileObj.path
        else:
            file = fileObj.get('upload')
            file_path = file.temporary_file_path()
        process = subprocess.run(
            f'file --mime-type -b "{file_path}"', shell=True, capture_output=True, text=True)
        if(process.returncode != 0):
            return False
        return process.stdout.strip('\n') == mime_type
    except Exception as e:
        print(e)
        return False


def is_csv_file(fileObj):
    try:
        if(isinstance(fileObj, File)):
            file = fileObj.upload
            file_path = fileObj.path
        else:
            file = fileObj.get('upload')
            file_path = file.temporary_file_path()
        pandas.read_csv(file_path, encoding="ISO-8859-1")
        return True
    except (csv.Error, UnicodeDecodeError, TypeError) as e:
        return False


def is_xlsx_file(fileObj):
    try:
        if(isinstance(fileObj, File)):
            file = fileObj.upload
            file_path = fileObj.path
        else:
            file = fileObj.get('upload')
            file_path = file.temporary_file_path()
        pandas.read_excel(file_path)
        return True
    except Exception as e:
        print(e)
        return False
