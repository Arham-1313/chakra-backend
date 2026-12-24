from hashlib import sha256

from lxml import etree as ET

from generator.utils.parse_xml import xml_parser, xml_to_json


def page_source(xml_page):
    """The file the editor is given for a page: its draft, or else its published file. None if neither."""
    return xml_page.draft_file or xml_page.file


def read_page(xml_page):
    """The page's JSON, body id, max id and version, all from one read of its file.

    The version is a fingerprint of the bytes, and the JSON is parsed from those same bytes, so the
    two always describe the same page. None when the page has no XML to read.
    """
    source = page_source(xml_page)
    if source is None:
        return None
    try:
        with open(source.path, 'rb') as handle:
            data = handle.read()
    except FileNotFoundError:
        return None
    counter = [0]
    json_data = xml_to_json(ET.fromstring(data, xml_parser()), counter)
    return {
        'json': json_data,
        'body_id': json_data['children'][1]['id'],
        'max_id': counter[0] + 1,
        'version': sha256(data).hexdigest(),
    }


def page_version(xml_page):
    """The fingerprint of the page's XML alone, for a check that does not need the JSON."""
    state = read_page(xml_page)
    return None if state is None else state['version']
