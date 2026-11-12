import shutil
import tempfile
from unittest import mock

from django.contrib.contenttypes.models import ContentType
from django.test import TestCase, override_settings

from chakra_auth.models import ChakraUser
from confman.constants import APPROVED_STATUS, PENDING_STATUS
from confman.models import Shorturl, Subdomain
from filemanager.models import File, Folder
from generator.models import XMLPage


class NullRequestingPersonTests(TestCase):
    """The requester FK is SET_NULL, so rows outlive the user who made them."""

    def setUp(self):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        override = override_settings(PERSONAL_ROOT=root)
        override.enable()
        self.addCleanup(override.disable)
        self.admin = ChakraUser.objects.create(
            username='admin', email='admin@iitr.ac.in', is_chakra_admin=True, is_conf_admin=True
        )
        self.folder = Folder.objects.create(folder_name='Dept')
        file = File.objects.create(file_name='index.xml', folder=self.folder)
        self.page = XMLPage.objects.create(title='Home', file=file)
        with mock.patch('confman.models.subdomain.create_subdomain_configuration'):
            self.subdomain = Subdomain.objects.create(
                folder=self.folder,
                shortname='dept',
                homepage=self.page,
                approval_status=APPROVED_STATUS,
                requesting_person=None,
            )
        self.shorturl = Shorturl.objects.create(
            object_id=self.page.pk,
            content_type=ContentType.objects.get_for_model(XMLPage),
            shorturl='dept-home',
            approval_status=PENDING_STATUS,
            requesting_person=None,
        )
        self.shorturl.subdomains.add(self.subdomain)
        self.client.force_login(self.admin)

    def assert_null_requester(self, data):
        self.assertIsNone(data['user_name'])
        self.assertIsNone(data['user_email'])

    def test_get_page_subdomains(self):
        response = self.client.get(f'/confman/subdomains/{self.page.pk}/get_page_subdomains/')
        self.assertEqual(response.status_code, 200)
        self.assert_null_requester(response.json()['subdomains'][0])

    def test_get_shorturls(self):
        response = self.client.get(f'/generator/xml_pages/{self.page.pk}/get_shorturls/')
        self.assertEqual(response.status_code, 200)
        data = response.json()[0]
        self.assert_null_requester(data)
        self.assert_null_requester(data['subdomains'][0])

    @mock.patch('confman.views.subdomain.SubdomainViewset.generate_email_template')
    @mock.patch('confman.views.subdomain._send_mail')
    def test_subdomain_approve_and_reject(self, send_mail, _template):
        url = f'/confman/subdomains/{self.subdomain.pk}'
        self.assertEqual(self.client.get(f'{url}/approve/').status_code, 200)
        self.assertEqual(self.client.post(f'{url}/reject/', {'rejection_reason': 'no'}).status_code, 200)
        self.assertEqual(send_mail.delay.call_count, 2)

    @mock.patch('confman.views.shorturl.ShorturlViewSet.generate_email_template')
    @mock.patch('confman.views.shorturl._send_mail')
    def test_shorturl_approve_and_reject(self, send_mail, _template):
        url = f'/confman/shorturls/{self.shorturl.pk}'
        self.assertEqual(self.client.get(f'{url}/approve/').status_code, 200)
        self.assertEqual(self.client.post(f'{url}/reject/', {'rejection_reason': 'no'}).status_code, 200)
        self.assertEqual(send_mail.delay.call_count, 2)

    def set_requester(self):
        requester = ChakraUser.objects.create(username='requester', email='requester@iitr.ac.in')
        Subdomain.objects.filter(pk=self.subdomain.pk).update(requesting_person=requester)
        Shorturl.objects.filter(pk=self.shorturl.pk).update(requesting_person=requester)
        return requester

    def assert_requester_mailed(self, send_mail, requester):
        for call in send_mail.delay.call_args_list:
            self.assertIn(requester.email, call.kwargs['recipients'])

    @mock.patch('confman.views.subdomain.SubdomainViewset.generate_email_template')
    @mock.patch('confman.views.subdomain._send_mail')
    def test_subdomain_approve_and_reject_mail_requester(self, send_mail, _template):
        requester = self.set_requester()
        url = f'/confman/subdomains/{self.subdomain.pk}'
        self.assertEqual(self.client.get(f'{url}/approve/').status_code, 200)
        self.assertEqual(self.client.post(f'{url}/reject/', {'rejection_reason': 'no'}).status_code, 200)
        self.assertEqual(send_mail.delay.call_count, 2)
        self.assert_requester_mailed(send_mail, requester)

    @mock.patch('confman.views.shorturl.ShorturlViewSet.generate_email_template')
    @mock.patch('confman.views.shorturl._send_mail')
    def test_shorturl_reject_mails_requester(self, send_mail, _template):
        requester = self.set_requester()
        url = f'/confman/shorturls/{self.shorturl.pk}'
        self.assertEqual(self.client.post(f'{url}/reject/', {'rejection_reason': 'no'}).status_code, 200)
        self.assert_requester_mailed(send_mail, requester)
