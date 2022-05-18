from generator.models import (
    XMLPage,
    Template,
    Header
)
from generator.utils.parse_xml import json_from_file


def get_breadcrumb_children(xml_page: XMLPage):
    """Generates breadcrumb children

    Args:
        xml_page (XMLPage): XMLPage object for which the breacrumb is being generated
    """
    breadcrumb_children = []
    # TODO: move this to env
    root_url = 'https://iitr.ac.in/'
    xml_file = xml_page.file if xml_page.file is not None else xml_page.draft_file

    filename = xml_file.file_name

    if 'index' not in filename.lower():
        breadcrumb_children.append({
            'label': 'TextLink',
            'link': '#',
            'innerText': xml_page.title
        })

    folder = xml_file.folder
    while folder.parent is not None:
        breadcrumb_children.insert(0, {
            'label': 'Icon',
            'data-icon': 'right_arrow_breadcrumb'
        })
        relative_path = folder.relative_path
        relative_path = relative_path.replace('XML/', '')
        breadcrumb_children.insert(0, {
            'label': 'TextLink',
            'innerText': folder.folder_name,
            'link': f'{root_url}{relative_path}'
        })
        folder = folder.parent
    return breadcrumb_children


def get_new_json(description: str, xml_page: XMLPage, template_id: None):
    """Generates Initial XML files

    Args:
        description (str): description of the xml page
        xml_page (XMLPage): XMLPage object for which the file is being generated
    """
    template_json = None

    draft_json = {
        'label': 'HTML',
        'children': [
            {'label': 'Head',
             'children': [
                 {
                     'label': 'Meta',
                     'name': 'title',
                     'content': xml_page.title
                 },
                 {
                     'label': 'Meta',
                     'name': 'description',
                     'content': description
                 },
                 {
                     'label': 'Meta',
                     'name': 'keywords',
                     'content': ''
                 },
                 {
                     'label': 'Meta',
                     'property': 'og:title',
                     'content': xml_page.title
                 },
                 {
                     'label': 'Meta',
                     'property': 'og:description',
                     'content': description
                 },
                 {
                     'label': 'Meta',
                     'name': 'twitter:title',
                     'content': xml_page.title
                 },
                 {
                     'label': 'Meta',
                     'name': 'twitter:description',
                     'content': description
                 }
             ],
             'title': xml_page.title
             },
            {'label': 'Body',
             'children': [
                 {'label': 'Header',
                  'header-url': Header.get_header(xml_page.id),
                  'children': []},
                 {'label': 'Menu',
                  'xml_page_id': str(xml_page.id)},
                 {'label': 'FullWidthContainer',
                  'background-color': 'gradient-blue',
                  'children': [
                      {'label': 'TitleBox',
                       'children': [{
                           'label': 'Breadcrumb',
                           'children': get_breadcrumb_children(xml_page)
                       },
                           {
                           'label': 'TypographyText',
                           'type': 'section-heading',
                           'innerText': xml_page.title,
                       },
                           {
                           'label': 'TypographyText',
                           'type': 'one-liner-captions',
                           'innerText': description,
                       }]}
                  ]}
             ]
             }
        ]
    }
    if template_id is not None:
        try:
            template = Template.objects.get(id=template_id)
            template_json, _ = json_from_file(template.path)
            draft_json['children'][1]['children'] += template_json['children']
        except Template.DoesNotExist:
            pass
    draft_json['children'][1]['children'].append({
        'label': 'Footer'
    })
    return draft_json
