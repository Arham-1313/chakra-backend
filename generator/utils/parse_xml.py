from lxml import etree as ET


def xml_to_json(xml_element: ET._Element):
    """Converts an xml element to corresponding JSON dict

    Args:
        xml_element (ET._Element): XML element to parse

    Returns:
        dict: JSON object parsed
    """
    component = {}
    component['label'] = xml_element.tag
    component['innerText'] = xml_element.text
    for key in xml_element.attrib:
        component[key] = xml_element.attrib.get(key)
    children = list()
    for child in xml_element:
        children.append(xml_to_json(child))
    if(len(children) != 0):
        component['children'] = children
    return component


def json_from_file(path: str):
    """Parses XML file at given path to JSON

    Args:
        path (str): XML file path to be parsed

    Returns:
        dict: JSON object conversion
    """
    xml_element = ET.parse(path).getroot()
    return xml_to_json(xml_element)
