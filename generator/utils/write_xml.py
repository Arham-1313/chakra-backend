from lxml import etree as ET
from .parse_csv import parse_csv
from django.core.validators import URLValidator
import urllib.parse
"""
JSON Format Reference
label is the tag, innerText and children are self-explanatory 
and all else are attributes
data = {
    'label': 'FullWidth',
    'innerText': 'something',
    'pos': '1', 
    'children': [
        {
            'label': 'FullWidth',
            'innerText': 'something',
            'pos': '1_1'
        },
        {
            'label': 'FullWidth',
            'innerText': 'something',
            'pos': '1_2'},
        {
            'label': 'FullWidth',
            'innerText': 'something',
            'pos': '1_2'},
        {
            'label': 'FullWidth',
            'innerText': 'something',
            'pos': '1_2'}
    ]
}
"""
validator = URLValidator()
def validate_link(url):
    
    if url == "#":
        return url
    
    url = urllib.parse.quote(url, safe='/?:')
    out = validator(url)
    if out is None:
        return url

def json_to_xml(data: dict):
    """Converts JSON dict into xml_element recursively with top down parsing

    Args:
        data (dict): JSON dict to convert

    Returns:
        etree._Element: XMLElement object parsed from JSON
    """
    label = data.get('label', None)
    if label is None:
        raise("Label none of an element!")
    if (label == 'Table' and data.get("src", "") is not ""):
        data = parse_csv(data.get("src"))

    root = ET.Element(label)
    for key in data.keys():
        if key in ['children', 'label', 'innerText', 'id']:
            continue
        key_value = data.get(key, None)
        if key == "link":
            key_value = validate_link(data.get(key, None))
        root.set(key, key_value)

    root.text = data.get('innerText', None)
    for child in data.get('children', []):
        root.append(json_to_xml(child))

    return root


def write_xml(data: dict, path: str):
    """Converts data into XML and writes in file at path

    Args:
        data (dict): JSON data dictionary
        path (str): path to store the XMLFile
    """
    xml_tree = json_to_xml(data)
    ET.indent(xml_tree, space="    ")
    with open(path, 'wb') as file:
        file.write(ET.tostring(xml_tree))
