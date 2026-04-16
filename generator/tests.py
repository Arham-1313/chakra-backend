import os
import shutil

from django.conf import settings
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APITestCase

from chakra_auth.models import ChakraUser
from filemanager.models import Folder
from generator.models import Footer
from generator.utils.transpiler import get_html_folder_from_xml_folder


class FooterModelTestCase(TestCase):
    """Test cases for Footer model"""

    def setUp(self):
        """Set up test fixtures"""
        # Create folder hierarchy: root -> department -> subdepartment
        self.root_folder = Folder.objects.create(folder_name='XML', parent=None)
        self.dept_folder = Folder.objects.create(folder_name='CSE', parent=self.root_folder)
        self.sub_folder = Folder.objects.create(folder_name='research', parent=self.dept_folder)

    def tearDown(self):
        """Clean up filesystem after tests"""
        if hasattr(settings, 'PERSONAL_ROOT') and '/tmp/' in settings.PERSONAL_ROOT:
            for item in os.listdir(settings.PERSONAL_ROOT):
                item_path = os.path.join(settings.PERSONAL_ROOT, item)
                if os.path.isdir(item_path):
                    shutil.rmtree(item_path)

    def test_footer_creation(self):
        """Test creating a footer config"""
        footer = Footer.objects.create(
            folder=self.dept_folder,
            contact_name='Dr. John Doe',
            contact_phone='+91-1234-567890',
            contact_email='john@iitr.ac.in',
        )
        self.assertEqual(footer.folder, self.dept_folder)
        self.assertEqual(footer.contact_name, 'Dr. John Doe')
        self.assertEqual(str(footer), f'Footer: {self.dept_folder.folder_name}')

    def test_footer_one_to_one_constraint(self):
        """Test that only one footer can exist per folder"""
        Footer.objects.create(folder=self.dept_folder, contact_name='Test Contact')
        with self.assertRaises(Exception):
            Footer.objects.create(folder=self.dept_folder, contact_name='Another Contact')

    def test_get_footer_config_by_folder_direct(self):
        """Test getting footer config for folder that has config"""
        Footer.objects.create(
            folder=self.dept_folder,
            contact_name='Department Contact',
            contact_phone='+91-9999-999999',
            contact_email='dept@iitr.ac.in',
        )
        config = Footer.get_footer_config_by_folder(self.dept_folder.id)
        self.assertIsNotNone(config)
        self.assertEqual(config['contact_name'], 'Department Contact')
        self.assertEqual(config['contact_phone'], '+91-9999-999999')

    def test_get_footer_config_by_folder_inheritance(self):
        """Test that subfolder inherits parent folder's footer config"""
        Footer.objects.create(
            folder=self.dept_folder, contact_name='Department Contact', contact_phone='+91-9999-999999'
        )
        # Get config for subfolder (should inherit from parent)
        config = Footer.get_footer_config_by_folder(self.sub_folder.id)
        self.assertIsNotNone(config)
        self.assertEqual(config['contact_name'], 'Department Contact')

    def test_get_footer_config_by_folder_no_config(self):
        """Test that None is returned when no footer config exists"""
        config = Footer.get_footer_config_by_folder(self.root_folder.id)
        self.assertIsNone(config)


class FooterAPITestCase(APITestCase):
    """Test cases for Footer API endpoints"""

    def setUp(self):
        """Set up test fixtures"""
        self.user = ChakraUser.objects.create_user(username='testadmin', password='password', is_staff=True)
        self.root_folder = Folder.objects.create(folder_name='XML', parent=None)
        self.dept_folder = Folder.objects.create(folder_name='CSE', parent=self.root_folder)

    def tearDown(self):
        """Clean up filesystem after tests"""
        if hasattr(settings, 'PERSONAL_ROOT') and '/tmp/' in settings.PERSONAL_ROOT:
            for item in os.listdir(settings.PERSONAL_ROOT):
                item_path = os.path.join(settings.PERSONAL_ROOT, item)
                if os.path.isdir(item_path):
                    shutil.rmtree(item_path)

    def test_list_footers_unauthenticated(self):
        """Test that unauthenticated users cannot list footers"""
        response = self.client.get('/generator/footer/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_by_folder_endpoint(self):
        """Test the by-folder endpoint returns correct config"""
        Footer.objects.create(
            folder=self.dept_folder,
            contact_name='Test Contact',
            contact_phone='+91-1111-111111',
            contact_email='test@iitr.ac.in',
        )
        self.client.force_authenticate(user=self.user)
        response = self.client.get(f'/generator/footer/by-folder/{self.dept_folder.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['contact_name'], 'Test Contact')
        self.assertTrue(response.data['is_custom'])

    def test_by_folder_endpoint_no_config(self):
        """Test that by-folder returns defaults when no config exists"""
        self.client.force_authenticate(user=self.user)
        response = self.client.get(f'/generator/footer/by-folder/{self.root_folder.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['is_custom'])
        # Should return default values
        self.assertEqual(response.data['contact_phone'], '+91-1332-285311')


class GetHtmlFolderFromXmlFolderTestCase(TestCase):
    """Test cases for get_html_folder_from_xml_folder auto-creation"""

    def setUp(self):
        self.xml_root = Folder.objects.create(folder_name='XML', parent=None)
        self.html_root = Folder.objects.create(folder_name='HTML', parent=None)
        self.xml_dept = Folder.objects.create(folder_name='Departments', parent=self.xml_root)

    def tearDown(self):
        if hasattr(settings, 'PERSONAL_ROOT') and '/tmp/' in settings.PERSONAL_ROOT:
            for item in os.listdir(settings.PERSONAL_ROOT):
                item_path = os.path.join(settings.PERSONAL_ROOT, item)
                if os.path.isdir(item_path):
                    shutil.rmtree(item_path)

    def test_returns_existing_html_folder(self):
        """When the HTML folder already exists, return it directly"""
        html_dept = Folder.objects.create(folder_name='Departments', parent=self.html_root)
        result = get_html_folder_from_xml_folder(self.xml_dept)
        self.assertEqual(result.pk, html_dept.pk)

    def test_creates_missing_html_folder(self):
        """When the HTML folder is missing, create it automatically"""
        result = get_html_folder_from_xml_folder(self.xml_dept)
        self.assertEqual(result.folder_name, 'Departments')
        self.assertEqual(result.parent, self.html_root)
        # Verify it was persisted
        self.assertTrue(Folder.objects.filter(parent=self.html_root, folder_name='Departments').exists())

    def test_creates_nested_missing_folders(self):
        """When multiple levels of HTML folders are missing, create them all"""
        xml_sub = Folder.objects.create(folder_name='Mathematics Department', parent=self.xml_dept)
        result = get_html_folder_from_xml_folder(xml_sub)
        self.assertEqual(result.folder_name, 'Mathematics Department')
        # Verify intermediate folder was also created
        html_dept = Folder.objects.get(parent=self.html_root, folder_name='Departments')
        self.assertEqual(result.parent, html_dept)

    def test_reuses_partial_existing_path(self):
        """When some folders exist and deeper ones don't, only create the missing ones"""
        html_dept = Folder.objects.create(folder_name='Departments', parent=self.html_root)
        xml_sub = Folder.objects.create(folder_name='Physics', parent=self.xml_dept)
        result = get_html_folder_from_xml_folder(xml_sub)
        self.assertEqual(result.folder_name, 'Physics')
        self.assertEqual(result.parent, html_dept)
        # Should not have created a duplicate Departments folder
        self.assertEqual(Folder.objects.filter(parent=self.html_root, folder_name='Departments').count(), 1)
