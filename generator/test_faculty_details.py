import os
import shutil
from unittest.mock import patch

from django.conf import settings
from rest_framework.test import APITestCase

from filemanager.models import Folder
from filemanager.utils.file import create_file
from generator.models import XMLPage
from generator.utils.get_faculty_details import get_faculty_details

TOKEN = 'facapp-test-token'  # stands in for FACULTY_PROFILE_TOKEN
PAGE_XML = '<Page><Head><Meta name="keywords" content="energy storage"/></Head><Body/></Page>'


@patch('generator.permissions.publish.FACULTY_PROFILE_TOKEN', TOKEN)
class FacultyDepartmentLookupTests(APITestCase):
    """Channeli sends department names whose capitalisation can differ from the folder name."""

    def setUp(self):
        self.centres = Folder.objects.create(folder_name='Centres', parent=Folder.objects.create(folder_name='XML'))
        self.page = self.faculty_page('Centre For Sustainable Energy', '800176')

    def tearDown(self):
        if '/tmp/' in settings.PERSONAL_ROOT or settings.PERSONAL_ROOT.startswith('/var/folders'):
            for item in os.listdir(settings.PERSONAL_ROOT):
                shutil.rmtree(os.path.join(settings.PERSONAL_ROOT, item), ignore_errors=True)

    def faculty_page(self, dept, emp_id):
        dept_folder = Folder.objects.create(folder_name=dept, parent=self.centres)
        faculty = Folder.objects.create(folder_name='Faculty', parent=dept_folder)
        file = create_file(parent_folder=faculty, file_name=f'{emp_id}.xml')
        with open(file.path, 'w') as handle:
            handle.write(PAGE_XML)
        return XMLPage.objects.create(title=emp_id, file=file)

    def test_keywords_found_when_department_case_differs(self):
        response = self.client.post(
            '/generator/keywords/',
            {'token': TOKEN, 'dept': 'Centre for Sustainable Energy', 'employee_id': '800176', 'action': 'get'},
        )

        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data[0]['keyword'], 'energy storage')

    def test_exact_case_folder_wins_over_a_case_variant(self):
        exact = self.faculty_page('Centre for Sustainable Energy', '800176')

        page, _, error, _ = get_faculty_details(dept='Centre for Sustainable Energy', emp_id='800176')

        self.assertFalse(error)
        self.assertEqual(page, exact)

    def test_unknown_department_is_still_rejected(self):
        _, _, error, response = get_faculty_details(dept='Centre for Nowhere', emp_id='800176')

        self.assertTrue(error)
        self.assertEqual(response.data, 'Incorrect dept name')
