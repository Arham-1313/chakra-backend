from generator.models import XMLPage
from generator.utils.parse_xml import json_from_file
from generator.utils.write_xml import write_xml
from generator.utils.transpiler import (
    generate_html,
    get_html_path_from_xml_path
)


def add_title_and_meta():
    """
    Script to add meta tags and title to existing xml and html pages
    """

    for xml_page_obj in XMLPage.objects.all():

        if xml_page_obj.draft_file is not None:

            json_file, id = json_from_file(xml_page_obj.draft_file.path)

            # to add all meta tags in a set and later check if any meta tag is repeated
            meta_tag_set = set()
            head_children_with_repetition = []
            for children in json_file['children'][0]['children']:
                children_without_id_and_innerText = children
                del children_without_id_and_innerText['id']
                del children_without_id_and_innerText['innerText']
                current_child = tuple(
                    children_without_id_and_innerText.items())
                if current_child not in meta_tag_set:
                    meta_tag_set.add(current_child)
                    head_children_with_repetition.append(
                        children_without_id_and_innerText)

            json_file['children'][0]['title'] = json_file['children'][1]['children'][2]['children'][0]['children'][1]['innerText']
            meta_json = {
                'label': 'Meta',
                'name': 'twitter:title',
                'content': json_file['children'][1]['children'][2]['children'][0]['children'][1]['innerText']
            }
            if meta_json not in head_children_with_repetition:
                json_file['children'][0]['children'].append(meta_json)

            meta_json = {
                'label': 'Meta',
                'name': 'twitter:description',
                'content': json_file['children'][1]['children'][2]['children'][0]['children'][2]['innerText']
            }
            if meta_json not in head_children_with_repetition:
                json_file['children'][0]['children'].append(meta_json)

            meta_json = {
                'label': 'Meta',
                'property': 'og:title',
                'content': json_file['children'][1]['children'][2]['children'][0]['children'][1]['innerText']
            }
            if meta_json not in head_children_with_repetition:
                json_file['children'][0]['children'].append(meta_json)

            meta_json = {
                'label': 'Meta',
                'property': 'og:description',
                'content': json_file['children'][1]['children'][2]['children'][0]['children'][2]['innerText']
            }
            if meta_json not in head_children_with_repetition:
                json_file['children'][0]['children'].append(meta_json)

            write_xml(json_file, xml_page_obj.draft_file.path)

        if xml_page_obj.file is not None:

            json_file, id = json_from_file(xml_page_obj.file.path)

            # to add all meta tags in a set and later check if any meta tag is repeated
            meta_tag_set = set()
            head_children_with_repetition = []
            for children in json_file['children'][0]['children']:
                children_without_id_and_innerText = children
                del children_without_id_and_innerText['id']
                del children_without_id_and_innerText['innerText']
                current_child = tuple(
                    children_without_id_and_innerText.items())
                if current_child not in meta_tag_set:
                    meta_tag_set.add(current_child)
                    head_children_with_repetition.append(
                        children_without_id_and_innerText)

            json_file['children'][0]['title'] = json_file['children'][1]['children'][2]['children'][0]['children'][1]['innerText']
            meta_json = {
                'label': 'Meta',
                'name': 'twitter:title',
                'content': json_file['children'][1]['children'][2]['children'][0]['children'][1]['innerText']
            }

            if meta_json not in head_children_with_repetition:
                json_file['children'][0]['children'].append(meta_json)

            meta_json = {
                'label': 'Meta',
                'name': 'twitter:description',
                'content': json_file['children'][1]['children'][2]['children'][0]['children'][2]['innerText']
            }

            if meta_json not in head_children_with_repetition:
                json_file['children'][0]['children'].append(meta_json)

            meta_json = {
                'label': 'Meta',
                'property': 'og:title',
                'content': json_file['children'][1]['children'][2]['children'][0]['children'][1]['innerText']
            }

            if meta_json not in head_children_with_repetition:
                json_file['children'][0]['children'].append(meta_json)

            meta_json = {
                'label': 'Meta',
                'property': 'og:description',
                'content': json_file['children'][1]['children'][2]['children'][0]['children'][2]['innerText']
            }

            if meta_json not in head_children_with_repetition:
                json_file['children'][0]['children'].append(meta_json)

            write_xml(json_file, xml_page_obj.file.path)

            html_path = get_html_path_from_xml_path(
                xml_page_obj.file.path
            )

            generate_html(xml_page_obj.file.path, html_path, False)
