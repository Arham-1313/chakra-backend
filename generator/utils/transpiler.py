import base64
import requests
import urllib.parse

from django.db.models import Q

from chakra_backend.settings import (
    XML_ROOT_URL,
    HTML_ROOT_URL,
    TRANSPILER_PATH,
    TRANSPILER_COMPONENTS_PATH,
    SERVER_URL,
    SECRET_FLASK

)

from filemanager.models import Folder
from filemanager.utils.file import get_file_from_path
from filemanager.utils.folder import get_folder_from_path
from generator.utils.parse_xml import json_from_file
from rest_framework import status


def generate_html(input_path: str, output_path: str = None, write_stdout: bool = False):
    from generator.models import XMLPage, Header

    # TODO: Correct the path of the header, footer parameters

    try:
        file = get_file_from_path(input_path)
        xml_page = XMLPage.objects.get(Q(file=file) | Q(draft_file=file))
        base64_json = xml_page.get_menu_for_page.menu.encode()
    except XMLPage.DoesNotExist:
        raise "Page not found"

    params = {
        'write_stdout': write_stdout,
        'input_path': input_path,
        'output_path': output_path if output_path is not None else "",
        'transpiler_components_path': urllib.parse.quote_plus(TRANSPILER_COMPONENTS_PATH),
        'transpiler_path': urllib.parse.quote_plus(TRANSPILER_PATH),
        'menu': base64.b64encode(base64_json),
        'header': Header.get_header(xml_page.id),
        'secret_token': SECRET_FLASK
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
    _replaced_path = path.replace("XML/", "HTML/")
    html_folder = get_folder_from_path(_replaced_path)
    return html_folder
