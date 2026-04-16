import base64
import json
import urllib.parse

import requests
from django.db.models import Q
from rest_framework import status

from chakra_backend.settings import (
    HTML_ROOT_URL,
    SECRET_FLASK,
    SERVER_URL,
    TRANSPILER_COMPONENTS_PATH,
    TRANSPILER_PATH,
    XML_ROOT_URL,
)
from filemanager.models import Folder
from filemanager.utils.file import get_file_from_path
from filemanager.utils.folder import create_folder, get_folder_from_path
from generator.constants import DEFAULT_FOOTER_CONFIG


def generate_html(input_path: str, output_path: str = None, write_stdout: bool = False):
    from generator.models import Header, XMLPage

    # TODO: Correct the path of the header, footer parameters

    try:
        file = get_file_from_path(input_path)
        xml_page = XMLPage.objects.get(Q(file=file) | Q(draft_file=file))
        base64_json = xml_page.get_menu_for_page.menu.encode()
    except XMLPage.DoesNotExist:
        raise ValueError('Page not found')

    header_url = Header.get_header(xml_page.id)
    footer_config = get_footer_config_json(xml_page.id)

    params = {
        'write_stdout': write_stdout,
        'input_path': input_path,
        'output_path': output_path if output_path is not None else '',
        'transpiler_components_path': urllib.parse.quote_plus(TRANSPILER_COMPONENTS_PATH),
        'transpiler_path': urllib.parse.quote_plus(TRANSPILER_PATH),
        'menu': base64.b64encode(base64_json),
        'header': header_url,
        'footer': footer_config,
        'secret_token': SECRET_FLASK,
    }

    # Prepare params for JSON - convert bytes to string
    json_params = {}
    for key, value in params.items():
        if isinstance(value, bytes):
            json_params[key] = value.decode('utf-8')
        else:
            json_params[key] = value

    res = requests.post(SERVER_URL, json=json_params)

    if res.status_code != status.HTTP_200_OK:
        error_msg = f'Error in generating html. Status: {res.status_code}'
        if hasattr(res, 'text') and res.text:
            error_msg += f', Response: {res.text[:500]}'
        raise Exception(error_msg)
    if write_stdout:
        return res.content


def get_footer_config_json(xml_page_id):
    """
    Get the footer config for a given XML page as base64 JSON.
    Returns base64 encoded JSON with contact details.
    Falls back to default values if no custom config exists.
    """
    from generator.models import Footer

    try:
        footer_config = Footer.get_footer_config(xml_page_id)
    except Exception:
        footer_config = None

    if not DEFAULT_FOOTER_CONFIG or not isinstance(DEFAULT_FOOTER_CONFIG, dict):
        default_config = {
            'contact_name': '',
            'contact_phone': '+91-1332-285311',
            'contact_email': 'registrar@iitr.ac.in',
        }
    else:
        default_config = DEFAULT_FOOTER_CONFIG.copy()

    if footer_config is not None and isinstance(footer_config, dict):
        final_config = {
            'contact_name': footer_config.get('contact_name') if footer_config.get('contact_name') is not None else '',
            'contact_phone': footer_config.get('contact_phone')
            if footer_config.get('contact_phone')
            else default_config.get('contact_phone', ''),
            'contact_email': footer_config.get('contact_email')
            if footer_config.get('contact_email')
            else default_config.get('contact_email', ''),
        }
    else:
        final_config = default_config.copy()
        final_config = {k: (v if v is not None else '') for k, v in final_config.items()}

    if not final_config:
        final_config = {
            'contact_name': '',
            'contact_phone': '+91-1332-285311',
            'contact_email': 'registrar@iitr.ac.in',
        }

    try:
        json_str = json.dumps(final_config)
        if not json_str or json_str == '{}':
            json_str = json.dumps(
                {
                    'contact_name': '',
                    'contact_phone': '+91-1332-285311',
                    'contact_email': 'registrar@iitr.ac.in',
                }
            )
        encoded = base64.b64encode(json_str.encode()).decode()
        if not encoded or len(encoded) == 0:
            encoded = base64.b64encode(
                json.dumps(
                    {
                        'contact_name': '',
                        'contact_phone': '+91-1332-285311',
                        'contact_email': 'registrar@iitr.ac.in',
                    }
                ).encode()
            ).decode()
        return encoded
    except Exception:
        return base64.b64encode(
            json.dumps(
                {
                    'contact_name': '',
                    'contact_phone': '+91-1332-285311',
                    'contact_email': 'registrar@iitr.ac.in',
                }
            ).encode()
        ).decode()


def get_xml_path_from_html_path(html_path: str):
    _replaced_path = html_path.replace(HTML_ROOT_URL, XML_ROOT_URL)
    _replaced_path = _replaced_path.replace('.html', '.xml')
    return _replaced_path


def get_html_path_from_xml_path(html_path: str):
    _replaced_path = html_path.replace(XML_ROOT_URL, HTML_ROOT_URL)
    _replaced_path = _replaced_path.replace('.xml', '.html')
    return _replaced_path


def get_html_folder_from_xml_folder(xml_folder):
    path = xml_folder.relative_path
    _replaced_path = path.replace('XML/', 'HTML/')
    try:
        html_folder = get_folder_from_path(_replaced_path)
    except Folder.DoesNotExist:
        html_folder = _create_html_folder_from_path(_replaced_path)
    return html_folder


def _create_html_folder_from_path(path):
    """
    Create missing HTML folder(s) by walking the path segments,
    reusing existing folders and creating any that are missing.
    """
    from django.conf import settings

    path = path.replace(settings.PERSONAL_ROOT, '')
    parts = [p for p in path.split('/') if p]
    parent = None
    folder = None
    for folder_name in parts:
        parent = folder
        try:
            folder = Folder.objects.get(parent=parent, folder_name=folder_name)
        except Folder.DoesNotExist:
            folder = create_folder(parent, folder_name)
    return folder
