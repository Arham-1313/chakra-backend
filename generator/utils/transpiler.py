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

    # Get header URL
    header_url = Header.get_header(xml_page.id)
    
    # Log header for debugging
    if not header_url or len(str(header_url)) == 0:
        logger.warning(f"header_url is empty/None for xml_page_id {xml_page.id}, input_path: {input_path}")
    else:
        logger.info(f"header_url retrieved for xml_page_id {xml_page.id}: {header_url}")
    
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
        'header': header_url,
        'footer': footer_config,
        'secret_token': SECRET_FLASK
    }
    
    # Verify header is in params
    if 'header' not in params:
        logger.error(f"header key missing from params dict for xml_page_id {xml_page.id}")
    elif not params['header'] or len(str(params['header'])) == 0:
        logger.warning(f"header value is empty/None in params dict for xml_page_id {xml_page.id}")
    else:
        logger.info(f"header value in params: {params['header']}")
    
    # Verify footer is in params
    if 'footer' not in params:
        logger.error(f"footer key missing from params dict for xml_page_id {xml_page.id}")
    elif not params['footer'] or len(params['footer']) == 0:
        logger.error(f"footer value is empty in params dict for xml_page_id {xml_page.id}")
    
    # Log the full request details for debugging
    try:
        # Build the full URL to see what's being sent
        from urllib.parse import urlencode
        query_string = urlencode(params)
        full_url = f"{SERVER_URL}?{query_string}"
        
        logger.info(f"=== Request to Scala Server ===")
        logger.info(f"Server URL: {SERVER_URL}")
        logger.info(f"Full URL length: {len(full_url)} characters")
        logger.info(f"Parameters:")
        for key, value in params.items():
            if key == 'secret_token':
                logger.info(f"  {key}: {'*' * min(len(str(value)), 20)} (hidden)")
            elif key == 'menu':
                logger.info(f"  {key}: {len(str(value))} bytes (base64 encoded)")
            elif key == 'header':
                logger.info(f"  {key}: {value if value else 'None/Empty'}")
                if value:
                    logger.info(f"  {key} (length): {len(str(value))} chars")
            elif key == 'footer':
                logger.info(f"  {key}: length={len(str(value))} chars")
                # Try to decode footer to see what's being sent
                try:
                    decoded_footer = base64.b64decode(value).decode('utf-8')
                    footer_dict = json.loads(decoded_footer)
                    logger.info(f"  {key} (decoded): {footer_dict}")
                except Exception as e:
                    logger.warning(f"  {key} (decoded): Could not decode - {e}")
                    logger.info(f"  {key} (raw first 100 chars): {str(value)[:100]}")
            else:
                value_str = str(value)
                if len(value_str) > 100:
                    logger.info(f"  {key}: {value_str[:100]}... (truncated, total length: {len(value_str)})")
                else:
                    logger.info(f"  {key}: {value_str}")
        
        # Log URL length warning if it's too long
        if len(full_url) > 2048:
            logger.warning(f"⚠️  WARNING: URL length ({len(full_url)}) exceeds 2048 characters! "
                          f"This may cause truncation on some servers/proxies.")
        
        logger.info(f"Full URL (first 500 chars): {full_url[:500]}...")
        logger.info(f"=== End Request Details ===")
    except Exception as e:
        logger.error(f"Error logging request details: {e}", exc_info=True)
    
    res = requests.get(SERVER_URL, params=params)
    
    # Log response details
    logger.info(f"=== Response from Scala Server ===")
    logger.info(f"Status Code: {res.status_code}")
    logger.info(f"Response Headers: {dict(res.headers)}")
    if hasattr(res, 'text') and res.text:
        logger.debug(f"Response text (first 500 chars): {res.text[:500]}")
    logger.info(f"Response content length: {len(res.content) if res.content else 0} bytes")
    logger.info(f"=== End Response Details ===")
    
    if res.status_code != status.HTTP_200_OK:
        error_msg = f"Error in generating html. Status: {res.status_code}"
        if hasattr(res, 'text') and res.text:
            error_msg += f", Response: {res.text[:500]}"
        logger.error(error_msg)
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
