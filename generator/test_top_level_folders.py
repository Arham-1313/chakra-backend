import shutil
import tempfile

from django.contrib.contenttypes.models import ContentType
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from chakra_auth.constants import NODE_MAINTAINER
from chakra_auth.models import ChakraUser, Permission
from filemanager.models import Folder


class TopLevelFolderTests(APITestCase):
    """A top-level folder (XML, HTML, JoshUsers) is never walked past: asking about it is an answer, not a 500."""

    def setUp(self):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        override = override_settings(PERSONAL_ROOT=root)
        override.enable()
        self.addCleanup(override.disable)
        self.xml = Folder.objects.create(folder_name='XML')
        self.departments = Folder.objects.create(folder_name='Departments', parent=self.xml)
        self.cse = Folder.objects.create(folder_name='CSE', parent=self.departments)
        self.user = ChakraUser.objects.create(username='user', email='user@iitr.ac.in')
        self.admin = ChakraUser.objects.create(username='admin', email='admin@iitr.ac.in', is_chakra_admin=True)
        self.client.force_authenticate(user=self.user)

    def maintain(self, folder):
        Permission.objects.create(
            user=self.user,
            role=NODE_MAINTAINER,
            content_type=ContentType.objects.get_for_model(Folder),
            object_id=folder.pk,
        )

    def test_a_page_cannot_be_created_under_the_top_level_folder_by_a_non_admin(self):
        response = self.client.post(
            '/generator/xml_pages/', {'parent_node_pk': self.xml.pk, 'title': 'x'}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_a_node_of_the_top_level_folder_is_read_without_error(self):
        response = self.client.get(f'/generator/node/{self.xml.pk}/')
        self.assertIn(response.status_code, (status.HTTP_200_OK, status.HTTP_403_FORBIDDEN))
        self.assertNotEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)

    def test_permissions_of_the_top_level_folder_are_listed_by_an_admin(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.get(f'/chakra_auth/user_permissions/?role={NODE_MAINTAINER}&pk={self.xml.pk}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_valid_nodes_of_a_maintainer_of_the_top_level_folder_is_answered(self):
        self.maintain(self.xml)
        response = self.client.get('/generator/valid_nodes/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_the_home_page_of_a_maintainer_of_the_top_level_folder_is_answered(self):
        self.maintain(self.xml)
        response = self.client.get('/generator/home/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
