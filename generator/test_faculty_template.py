import os
import shutil
from unittest.mock import patch

from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from lxml import etree as ET
from rest_framework import status
from rest_framework.test import APITestCase

from chakra_auth.constants import NODE_MAINTAINER
from chakra_auth.models import ChakraUser, Permission
from chakra_backend import settings as chakra_settings
from filemanager.models import Folder
from generator.models import Template, XMLPage

FACULTY_PROFILE_TEMPLATE_ID = 7  # the Faculty Profile template's id on production
TEMPLATES_DIR = os.path.join(settings.PERSONAL_ROOT, 'faculty-template-test-templates')


@patch.object(chakra_settings, 'TEMPLATES_PATH', TEMPLATES_DIR)  # Template.path reads this module
class NewFacultyPageTests(APITestCase):
    """A page made from the Faculty Profile template must get a FacultyProfile section.

    On production the template files went missing, and new faculty pages came out
    with only Header, Menu and Footer: nothing to show and no Faculty Profile in the editor.
    """

    def setUp(self):
        os.makedirs(TEMPLATES_DIR, exist_ok=True)
        departments = Folder.objects.create(folder_name='Departments', parent=Folder.objects.create(folder_name='XML'))
        dept = Folder.objects.create(folder_name='Mechanical and Industrial Engineering Department', parent=departments)
        self.faculty = Folder.objects.create(
            folder_name='Faculty', parent=Folder.objects.create(folder_name='People', parent=dept)
        )
        user = ChakraUser.objects.create_user(username='editor', password='x')
        Permission.objects.create(
            user=user,
            role=NODE_MAINTAINER,
            content_type=ContentType.objects.get_for_model(Folder),
            object_id=dept.pk,
        )
        self.client.force_authenticate(user=user)

    def tearDown(self):
        if '/tmp/' in settings.PERSONAL_ROOT or settings.PERSONAL_ROOT.startswith('/var/folders'):
            for item in os.listdir(settings.PERSONAL_ROOT):
                path = os.path.join(settings.PERSONAL_ROOT, item)
                if os.path.isdir(path):
                    shutil.rmtree(path, ignore_errors=True)

    def create_page(self, title, template_id=FACULTY_PROFILE_TEMPLATE_ID):
        # the editor always sends template_id; '' means no template
        data = {
            'title': title,
            'description': 'Visiting Faculty',
            'parent_node_pk': self.faculty.pk,
            'template_id': template_id,
        }
        response = self.client.post('/generator/xml_pages/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        page = XMLPage.objects.get(pk=response.data['id'])
        return page, ET.parse(page.draft_file.path).getroot().find('Body')

    def faculty_template(self, xml):
        template = Template.objects.create(id=FACULTY_PROFILE_TEMPLATE_ID, name='Faculty Profile')
        with open(template.path, 'w') as handle:
            handle.write(xml)

    def sections(self, body):
        return [(child.tag, child.get('employee_id')) for child in body]

    def test_template_row_missing(self):
        _, body = self.create_page('800180')

        self.assertEqual(
            self.sections(body), [('Header', None), ('Menu', None), ('FacultyProfile', '800180'), ('Footer', None)]
        )

    def test_template_file_missing(self):
        # the production state: the Template row exists, its XML file does not
        Template.objects.create(id=FACULTY_PROFILE_TEMPLATE_ID, name='Faculty Profile')

        page, body = self.create_page('800180')

        self.assertEqual(
            self.sections(body), [('Header', None), ('Menu', None), ('FacultyProfile', '800180'), ('Footer', None)]
        )
        response = self.client.get(f'/generator/xml_pages/{page.pk}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        labels = [child['label'] for child in response.data['json']['children'][1]['children']]
        self.assertEqual(
            labels[2:-1], ['FacultyProfile'], 'the editor Page Index lists Body sections between Menu and Footer'
        )

    def test_template_file_used_and_employee_id_filled(self):
        self.faculty_template('<Body><FacultyProfile employee_id=""/></Body>')

        _, body = self.create_page('800180')

        self.assertEqual(
            self.sections(body), [('Header', None), ('Menu', None), ('FacultyProfile', '800180'), ('Footer', None)]
        )

    def test_template_employee_id_is_kept(self):
        self.faculty_template('<Body><FacultyProfile employee_id="100421"/></Body>')

        _, body = self.create_page('800180')

        self.assertEqual(self.sections(body)[2], ('FacultyProfile', '100421'))

    def test_template_without_profile_gets_one(self):
        self.faculty_template('<Body><Paragraph>About</Paragraph></Body>')

        _, body = self.create_page('800180')

        self.assertEqual(
            [tag for tag, _ in self.sections(body)], ['Header', 'Menu', 'Paragraph', 'FacultyProfile', 'Footer']
        )

    def test_title_not_an_employee_number(self):
        _, body = self.create_page('Dr Someone')

        self.assertEqual(self.sections(body)[2], ('FacultyProfile', ''))

    def test_other_pages_unchanged(self):
        _, body = self.create_page('800180', template_id='')

        self.assertEqual([child.tag for child in body], ['Header', 'Menu', 'FullWidthContainer', 'Footer'])

    def test_nested_template_profile_is_filled_not_duplicated(self):
        self.faculty_template('<Body><FullWidthContainer><FacultyProfile employee_id=""/></FullWidthContainer></Body>')

        _, body = self.create_page('800180')

        self.assertEqual([child.tag for child in body], ['Header', 'Menu', 'FullWidthContainer', 'Footer'])
        self.assertEqual([p.get('employee_id') for p in body.iter('FacultyProfile')], ['800180'])
