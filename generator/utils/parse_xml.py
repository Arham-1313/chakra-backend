from urllib.parse import unquote_plus

from lxml import etree as ET


def xml_parser():
    """A new parser for page XML. Entities stay unresolved and nothing outside the document is loaded."""
    return ET.XMLParser(resolve_entities=False, no_network=True, load_dtd=False, huge_tree=False)


def parse_xml_file(path: str):
    """Parses the XML file at path with the shared parser options."""
    return ET.parse(path, xml_parser())


def xml_to_json(xml_element: ET._Element, counter: list = None):
    """Converts an xml element to corresponding JSON dict

    Args:
        xml_element (ET._Element): XML element to parse
        counter (list): single-element list holding the id counter for this parse

    Returns:
        dict: JSON object parsed
    """
    if counter is None:
        counter = [0]
    component = {}
    component['label'] = xml_element.tag
    component['innerText'] = xml_element.text
    if xml_element.text is None:
        component['innerText'] = ''
    component['id'] = str(counter[0] + 1)
    for key in xml_element.attrib:
        if key == 'link':
            component[key] = unquote_plus(xml_element.attrib.get(key))
        else:
            component[key] = xml_element.attrib.get(key)
    children = list()
    if xml_element.tag != 'Table':
        for child in xml_element:
            if child.tag is ET.Entity:
                continue
            counter[0] += 1
            children.append(xml_to_json(child, counter))
    if len(children) != 0:
        component['children'] = children
    return component


def get_xml_keywords(path: str):
    tree = parse_xml_file(path)
    res = ''
    for meta in tree.findall('.//Meta'):
        res += meta.get('content', '') + ' '
    res = res.strip()
    return res


def get_description(obj):
    tree = parse_xml_file(obj.file.path)
    meta = tree.find('.//Meta[@name="description"]')
    return meta.get('content', '') if meta is not None else ''


def json_from_file(path: str):
    """Parses XML file at given path to JSON

    Args:
        path (str): XML file path to be parsed

    Returns:
        dict: JSON object conversion
    """
    counter = [0]
    xml_element = parse_xml_file(path).getroot()
    json_data = xml_to_json(xml_element, counter)
    return json_data, counter[0] + 1
