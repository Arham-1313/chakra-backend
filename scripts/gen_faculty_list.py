from generator.models import XMLPage, Header
from filemanager.models.folder import Folder

from filemanager.utils.file import create_file

from generator.utils.write_meta import get_breadcrumb_children
from generator.utils.write_xml import write_xml
from scripts.faculty_lists import DEPARTMENTS, CENTRES


def gen_faculty_list(name, code):

    faculty_list_json = {
        'label': 'HTML',
        'children': [
            {'label': 'Head',
             'children': [
                 {
                     'label': 'Meta',
                     'name': 'title',
                     'content': ''
                 },
                 {
                     'label': 'Meta',
                     'name': 'description',
                     'content': ''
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
                  'header-url': 'Header.get_header(xml_page.id)',
                  'children': []},
                 {'label': 'Menu',
                  'xml_page_id': 'str(xml_page.id)'},
                 {'label': 'FullWidthContainer',
                  'background-color': 'gradient-blue',
                  'children': [
                      {'label': 'TitleBox',
                       'children': [{
                           'label': 'Breadcrumb',
                           'children': 'get_breadcrumb_children(xml_page)'
                       },
                           {
                           'label': 'TypographyText',
                           'type': 'section-heading',
                           'innerText': 'xml_page.title',
                       },
                           {
                           'label': 'TypographyText',
                           'type': 'one-liner-captions',
                           'innerText': 'description',
                       }]}
                  ]},
                 {
                     'label': 'FullWidthContainer',
                     'children': [{
                         'label': 'FacultyList',
                         'department_code': ''
                     }]
                 }
             ]
             }
        ]
    }

    folder = None

    # Check if the folder returned is in XML folder

    for f in Folder.objects.filter(folder_name=name):
        if 'XML' in f.relative_path:
            folder = f
            break

    draft_file = create_file(
        parent_folder=folder,
        file_name=f"Faculties.xml.draft",
        override=False
    )

    xml_page_obj = XMLPage.objects.create(
        title="Faculties.xml.draft",
        draft_file=draft_file
    )

    faculty_list_json['children'][0]['children'][0]['content'] = f"Faculties"
    faculty_list_json['children'][0]['children'][1][
        'content'] = f"List of Faculties in {name}"

    faculty_list_json['children'][1]['children'][0]['header-url'] = Header.get_header(
        xml_page_obj.id)
    faculty_list_json['children'][1]['children'][1]['xml_page_id'] = str(
        xml_page_obj.id)
    faculty_list_json['children'][1]['children'][2]['children'][0]['children'][0]['children'] = get_breadcrumb_children(
        xml_page_obj)
    faculty_list_json['children'][1]['children'][2]['children'][0]['children'][1]['innerText'] = 'Faculties'
    faculty_list_json['children'][1]['children'][2]['children'][0][
        'children'][2]['innerText'] = f"List of Faculties in {name}"
    faculty_list_json['children'][1]['children'][2]['children'][0][
        'children'][0]['inner_text'] = f"List of Faculties in {name}"

    faculty_list_json['children'][1]['children'][3]['children'][0]['department_code'] = code

    write_xml(faculty_list_json, xml_page_obj.draft_file.path)



def gen_all_faculy_lists():

    # Create faculty list of all departments first
    for name, code in DEPARTMENTS.items():
        gen_faculty_list(name, code)
    
    #Create faculty list of all centres
    for name, code in CENTRES.items():
        gen_faculty_list(name, code)
    
