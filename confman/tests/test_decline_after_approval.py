import os
import shutil
import tempfile
from unittest import mock

from django.contrib.contenttypes.models import ContentType
from django.test import TestCase, override_settings

from chakra_auth.models import ChakraUser
from confman.constants import APPROVED_STATUS, FACULTY_SHORT_URL, FOLDER_SHORT_URL, PENDING_STATUS
from confman.models import Shorturl, Subdomain
from filemanager.models import Folder
from filemanager.utils.file import create_file
from generator.models import Page, XMLPage

SUBDOMAIN_TEMPLATE = 'server { server_name $short_name; root $path; index $home_page; }\n'


def use_temporary_root(test):
    root = tempfile.mkdtemp()
    test.addCleanup(shutil.rmtree, root, ignore_errors=True)
    override = override_settings(PERSONAL_ROOT=root)
    override.enable()
    test.addCleanup(override.disable)
    return root


@mock.patch('confman.views.subdomain.SubdomainViewset.generate_email_template')
@mock.patch('confman.views.subdomain._send_mail')
class SubdomainDeclinedAfterApprovalTests(TestCase):
    def setUp(self):
        root = use_temporary_root(self)
        template = os.path.join(root, 'subdomain_template.txt')
        with open(template, 'w') as handle:
            handle.write(SUBDOMAIN_TEMPLATE)
        self.subdomain_dir = os.path.join(root, 'subdomains')
        self.shorturl_dir = os.path.join(root, 'shorturls')
        for name, value in (
            ('SUBDOMAIN_TEMPLATE', template),
            ('SUBDOMAIN_DIR', self.subdomain_dir),
            ('SHORT_URL_DIR', self.shorturl_dir),
        ):
            patcher = mock.patch(f'confman.signals.subdomain.{name}', value)
            patcher.start()
            self.addCleanup(patcher.stop)
        os.makedirs(self.shorturl_dir)
        self.folder = Folder.objects.create(folder_name='CSE', parent=Folder.objects.create(folder_name='XML'))
        self.client.force_login(
            ChakraUser.objects.create(username='admin', email='admin@iitr.ac.in', is_conf_admin=True)
        )

    def conf(self, shortname):
        return os.path.join(self.subdomain_dir, f'{shortname}.conf')

    def approved_subdomain(self):
        subdomain = Subdomain.objects.create(folder=self.folder, shortname='cse', approval_status=APPROVED_STATUS)
        with open(os.path.join(self.shorturl_dir, 'cse.conf'), 'w') as handle:
            handle.write('location = "/cse-hod" {}\n')
        self.assertTrue(os.path.exists(self.conf('cse')))
        return subdomain

    def decline(self, subdomain):
        response = self.client.post(f'/confman/subdomains/{subdomain.pk}/reject/', {'rejection_reason': 'revoked'})
        self.assertEqual(response.status_code, 200)

    def test_declining_an_approved_subdomain_takes_it_offline(self, _send_mail, _template):
        self.decline(self.approved_subdomain())
        self.assertFalse(os.path.exists(self.conf('cse')))
        self.assertFalse(os.path.exists(os.path.join(self.shorturl_dir, 'cse.conf')))

    def test_declining_a_rename_keeps_the_approved_name_online(self, _send_mail, _template):
        subdomain = self.approved_subdomain()
        Subdomain.objects.filter(pk=subdomain.pk).update(
            shortname='cse-new', prev_shortname='cse', approval_status=PENDING_STATUS
        )
        self.decline(subdomain)
        self.assertTrue(os.path.exists(self.conf('cse')))


@mock.patch('confman.views.shorturl.ShorturlViewSet.generate_email_template')
@mock.patch('confman.views.shorturl._send_mail')
@mock.patch('confman.signals.short_url.create_shorturl_configuration.delay')
class ShorturlDeclinedAfterApprovalTests(TestCase):
    def setUp(self):
        use_temporary_root(self)
        folder = Folder.objects.create(folder_name='CSE', parent=Folder.objects.create(folder_name='XML'))
        html_folder = Folder.objects.create(folder_name='CSE', parent=Folder.objects.create(folder_name='HTML'))
        self.page = XMLPage.objects.create(
            title='HOD',
            file=create_file(parent_folder=folder, file_name='hod.xml'),
            page=Page.objects.create(file=create_file(parent_folder=html_folder, file_name='hod.html')),
        )
        self.client.force_login(
            ChakraUser.objects.create(username='admin', email='admin@iitr.ac.in', is_conf_admin=True)
        )

    def shorturl(self, approval_status, url_type=FACULTY_SHORT_URL):
        return Shorturl.objects.create(
            content_type=ContentType.objects.get_for_model(XMLPage),
            object_id=self.page.pk,
            shorturl='cse-hod',
            url_type=url_type,
            approval_status=approval_status,
        )

    def decline(self, shorturl):
        response = self.client.post(f'/confman/shorturls/{shorturl.pk}/reject/', {'rejection_reason': 'revoked'})
        self.assertEqual(response.status_code, 200)

    def test_declining_an_approved_shorturl_regenerates_the_config(self, regenerate, _send_mail, _template):
        shorturl = self.shorturl(APPROVED_STATUS)
        regenerate.reset_mock()
        self.decline(shorturl)
        regenerate.assert_called_once_with()

    def test_declining_a_pending_shorturl_leaves_the_config_alone(self, regenerate, _send_mail, _template):
        self.decline(self.shorturl(PENDING_STATUS))
        regenerate.assert_not_called()

    def test_declining_a_folder_shorturl_leaves_the_config_alone(self, regenerate, _send_mail, _template):
        self.decline(self.shorturl(APPROVED_STATUS, url_type=FOLDER_SHORT_URL))
        regenerate.assert_not_called()
