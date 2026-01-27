import base64
import json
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
from generator.constants import DEFAULT_FOOTER_CONFIG
from generator.utils.parse_xml import json_from_file
from rest_framework import status


def generate_html(input_path: str, output_path: str = None, write_stdout: bool = False):
    from generator.models import XMLPage, Header, Footer
    import logging

    logger = logging.getLogger(__name__)

    # TODO: Correct the path of the header, footer parameters

    try:
        file = get_file_from_path(input_path)
        xml_page = XMLPage.objects.get(Q(file=file) | Q(draft_file=file))
        base64_json = xml_page.get_menu_for_page.menu.encode()
    except XMLPage.DoesNotExist:
        raise ValueError("Page not found")

    # Get footer config as base64 JSON (similar to menu)
    footer_config = get_footer_config_json(xml_page.id)
    
    # Log footer config for debugging
    if not footer_config or len(footer_config) == 0:
        logger.error(f"footer_config is empty for xml_page_id {xml_page.id}, input_path: {input_path}")
    else:
        logger.info(f"footer_config length: {len(footer_config)} for xml_page_id {xml_page.id}")
        logger.debug(f"footer_config (first 100 chars): {footer_config[:100]}")

    params = {
        'write_stdout': write_stdout,
        'input_path': input_path,
        'output_path': output_path if output_path is not None else "",
        'transpiler_components_path': urllib.parse.quote_plus(TRANSPILER_COMPONENTS_PATH),
        'transpiler_path': urllib.parse.quote_plus(TRANSPILER_PATH),
        'menu': base64.b64encode(base64_json),
        'header': Header.get_header(xml_page.id),
        'footer': footer_config,
        'secret_token': SECRET_FLASK
    }
    
    # Verify footer is in params
    if 'footer' not in params:
        logger.error(f"footer key missing from params dict for xml_page_id {xml_page.id}")
    elif not params['footer'] or len(params['footer']) == 0:
        logger.error(f"footer value is empty in params dict for xml_page_id {xml_page.id}")
    
    res = requests.get(SERVER_URL, params=params)
    if res.status_code != status.HTTP_200_OK:
        error_msg = f"Error in generating html. Status: {res.status_code}"
        if hasattr(res, 'text') and res.text:
            error_msg += f", Response: {res.text[:500]}"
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
    import logging

    logger = logging.getLogger(__name__)

    try:
        footer_config = Footer.get_footer_config(xml_page_id)
    except Exception as e:
        logger.error(f"Error getting footer config for xml_page_id {xml_page_id}: {e}", exc_info=True)
        footer_config = None

    # Ensure DEFAULT_FOOTER_CONFIG is available and valid
    if not DEFAULT_FOOTER_CONFIG or not isinstance(DEFAULT_FOOTER_CONFIG, dict):
        logger.error(f"DEFAULT_FOOTER_CONFIG is invalid: {DEFAULT_FOOTER_CONFIG}")
        # Fallback hardcoded values if DEFAULT_FOOTER_CONFIG is broken
        default_config = {
            'contact_name': '',
            'contact_phone': '+91-1332-285311',
            'contact_email': 'registrar@iitr.ac.in',
        }
    else:
        default_config = DEFAULT_FOOTER_CONFIG.copy()

    # Merge with defaults - use custom values if provided, otherwise defaults
    # Convert None to empty string to avoid JSON null values
    if footer_config is not None and isinstance(footer_config, dict):
        final_config = {
            'contact_name': footer_config.get('contact_name') if footer_config.get('contact_name') is not None else '',
            'contact_phone': footer_config.get('contact_phone') if footer_config.get('contact_phone') else default_config.get('contact_phone', ''),
            'contact_email': footer_config.get('contact_email') if footer_config.get('contact_email') else default_config.get('contact_email', ''),
        }
    else:
        final_config = default_config.copy()
        final_config = {k: (v if v is not None else '')
                        for k, v in final_config.items()}

    # Ensure final_config is not empty
    if not final_config:
        logger.error(f"final_config is empty for xml_page_id {xml_page_id}, using hardcoded fallback")
        final_config = {
            'contact_name': '',
            'contact_phone': '+91-1332-285311',
            'contact_email': 'registrar@iitr.ac.in',
        }

    # Return base64 encoded JSON
    try:
        json_str = json.dumps(final_config)
        if not json_str or json_str == '{}':
            logger.error(f"JSON serialization produced empty string for xml_page_id {xml_page_id}")
            # Fallback to default JSON
            json_str = json.dumps({
                'contact_name': '',
                'contact_phone': '+91-1332-285311',
                'contact_email': 'registrar@iitr.ac.in',
            })
        encoded = base64.b64encode(json_str.encode()).decode()
        if not encoded or len(encoded) == 0:
            logger.error(f"Base64 encoding produced empty string for xml_page_id {xml_page_id}")
            # Fallback encoding
            encoded = base64.b64encode(json.dumps({
                'contact_name': '',
                'contact_phone': '+91-1332-285311',
                'contact_email': 'registrar@iitr.ac.in',
            }).encode()).decode()
        return encoded
    except Exception as e:
        logger.error(f"Error encoding footer config for xml_page_id {xml_page_id}: {e}", exc_info=True)
        # Return a safe fallback base64 encoded JSON
        return base64.b64encode(json.dumps({
            'contact_name': '',
            'contact_phone': '+91-1332-285311',
            'contact_email': 'registrar@iitr.ac.in',
        }).encode()).decode()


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
