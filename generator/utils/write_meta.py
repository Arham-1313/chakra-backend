from generator.models import XMLPage


def get_breadcrumb_children(xml_page: XMLPage):
    """Generates breadcrumb children

    Args:
        xml_page (XMLPage): XMLPage object for which the breacrumb is being generated
    """
    breadcrumb_children = []
    # TODO: move this to env
    root_url = 'https://iitr.ac.in/'
    xml_file = xml_page.file if xml_page.file is not None else xml_page.draft_file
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
        breadcrumb_children.insert(0, {
            'label': 'TextLink',
            'innerText': folder.folder_name,
            'link': f'{root_url}{folder.get_path()}'
        })
        folder = folder.parent
    return breadcrumb_children


def get_new_json(description: str, xml_page: XMLPage):
    """Generates Initial XML files

    Args:
        description (str): description of the xml page
        xml_page (XMLPage): XMLPage object for which the file is being generated
    """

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
                 }
             ]},
            {'label': 'Body',
             'children': [
                 {'label': 'Header',
                  'children': []},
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
                  ]},
                 {'label': 'Footer',
                  'children': []},
             ]
             }
        ]
    }

    return draft_json
