from generator.models import XMLPage, Header
from filemanager.models.folder import Folder

from filemanager.utils.file import create_file

from generator.utils.write_meta import get_breadcrumb_children
from generator.utils.write_xml import write_xml

from scripts.faculty_ids import DEPARTMENTS


def gen_faculty_profile(dept_name, employee_id, name, designation):

    faculty_profile_json = {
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
                     'label': 'FacultyProfile',
                     'employee_id': 100421
                 }
             ]
             }
        ]
    }

    folder = None

    # Check if the folder returned is in XML folder

    for f in Folder.objects.filter(folder_name=f"{dept_name}"):
        if 'XML' in f.relative_path:
            folder = f
            break

    # Get to People/Faculty folder in this folder
    folder = folder.folders.get(folder_name='People')
    folder = folder.folders.get(folder_name='Faculty')

    print(folder)
    draft_file = create_file(
        parent_folder=folder,
        file_name=f"{name}.xml.draft",
        override=False
    )

    xml_page_obj = XMLPage.objects.create(
        title=f"{name}.xml.draft",
        draft_file=draft_file
    )

    faculty_profile_json['children'][0]['children'][0]['content'] = f"{name}"
    faculty_profile_json['children'][0]['children'][1][
        'content'] = f"{designation}"

    faculty_profile_json['children'][1]['children'][0]['header-url'] = Header.get_header(
        xml_page_obj.id)
    faculty_profile_json['children'][1]['children'][1]['xml_page_id'] = str(
        xml_page_obj.id)
    faculty_profile_json['children'][1]['children'][2]['children'][0]['children'][0]['children'] = get_breadcrumb_children(
        xml_page_obj)
    faculty_profile_json['children'][1]['children'][2][
        'children'][0]['children'][1]['innerText'] = f'{name}'
    faculty_profile_json['children'][1]['children'][2]['children'][0][
        'children'][2]['innerText'] = f"{designation}"
    faculty_profile_json['children'][1]['children'][2]['children'][0][
        'children'][0]['inner_text'] = f"{designation}"

    faculty_profile_json['children'][1]['children'][3]['employee_id'] = employee_id

    write_xml(faculty_profile_json, xml_page_obj.draft_file.path)


def gen_all_faculy_profiles():

    # Create faculty list of all departments and Centres first
    for name, faculties in DEPARTMENTS.items():
        for faculty in faculties:
            print(name, faculty)
            gen_faculty_profile(
                name, faculty['employee_id'], faculty['name'], faculty['designation'])
