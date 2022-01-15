import subprocess
from turtle import write_docstringdict
import requests
import urllib.parse
from cms_generator.settings import (
    XML_ROOT_URL,
    HTML_ROOT_URL,
    TRANSPILER_PATH,
    TRANSPILER_COMPONENTS_PATH,
    SERVER_URL

)
from filemanager.models import Folder
from rest_framework import status


def generate_html(input_path: str, output_path: str = None, write_stdout: bool = False):
    # TODO: Correct the path of the header, footer parameters
    params = {
        'write_stdout': write_stdout,
        'input_path': input_path,
        'output_path': output_path if output_path is not None else "",
        'transpiler_components_path': urllib.parse.quote_plus(TRANSPILER_COMPONENTS_PATH),
        'transpiler_path': urllib.parse.quote_plus(TRANSPILER_PATH)
    }
    res = requests.get(SERVER_URL, params=params)
    if res.status_code != status.HTTP_200_OK:
        raise "Error in generating html"
    if write_stdout:
        return res.content


def get_xml_path_from_html_path(html_path: str):

    _replaced_path = html_path.replace(HTML_ROOT_URL, XML_ROOT_URL)
    _replaced_path = _replaced_path.replace(".html", ".xml")
    return _replaced_path


def get_html_path_from_xml_path(html_path: str):

    _replaced_path = html_path.replace(XML_ROOT_URL, HTML_ROOT_URL)
    _replaced_path = _replaced_path.replace(".xml", ".html")
    return _replaced_path


def get_html_folder_from_xml_folder(xml_folder):
    # TODO: Think of a way to get corresponding html folder
    path = xml_folder.relative_path
    print(path)
    _replaced_path = path.replace("XML/", "HTML/")
    print(_replaced_path)
    print([folder for folder in Folder.objects.all(
    ) if folder.relative_path == _replaced_path])
    html_folder = [folder for folder in Folder.objects.all(
    ) if folder.relative_path == _replaced_path][0]
    return html_folder
