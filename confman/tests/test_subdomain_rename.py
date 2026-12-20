import os
import shutil
import tempfile
from unittest import mock

from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings

from chakra_auth.models import ChakraUser
from confman.constants import APPROVED_STATUS, PENDING_STATUS
from confman.models import Subdomain
from filemanager.models import Folder

SUBDOMAIN_TEMPLATE = 'server { server_name $short_name; root $path; index $home_page; }\n'


class SubdomainRenameTestCase(TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        override = override_settings(PERSONAL_ROOT=self.root)
        override.enable()
        self.addCleanup(override.disable)
        template = os.path.join(self.root, 'subdomain_template.txt')
        with open(template, 'w') as handle:
            handle.write(SUBDOMAIN_TEMPLATE)
        self.subdomain_dir = os.path.join(self.root, 'subdomains')
        self.shorturl_dir = os.path.join(self.root, 'shorturls')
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

    def write(self, *parts):
        path = os.path.join(self.root, *parts)
        with open(path, 'w') as handle:
            handle.write('location = "/cse-hod" {}\n')
        return path


@mock.patch('confman.views.subdomain.SubdomainViewset.generate_email_template')
@mock.patch('confman.views.subdomain._send_mail')
class SubdomainPartialUpdateTests(SubdomainRenameTestCase):
    def setUp(self):
        super().setUp()
        self.admin = ChakraUser.objects.create(username='admin', email='admin@iitr.ac.in', is_chakra_admin=True)
        self.subdomain = Subdomain.objects.create(folder=self.folder, shortname='cse', approval_status=APPROVED_STATUS)

    def patch(self, data):
        return self.client.patch(
            f'/confman/subdomains/{self.subdomain.pk}/', data=data, content_type='application/json'
        )

    def test_patch_requires_login(self, _send_mail, _template):
        response = self.patch({'shortname': 'cse-new', 'prev_shortname': 'other'})
        self.assertIn(response.status_code, (401, 403))
        self.subdomain.refresh_from_db()
        self.assertEqual(self.subdomain.shortname, 'cse')
        self.assertIsNone(self.subdomain.prev_shortname)

    def test_patch_does_not_accept_a_previous_name(self, _send_mail, _template):
        self.client.force_login(self.admin)
        for value in ('other', 'sub/dir'):
            self.patch({'prev_shortname': value})
            self.subdomain.refresh_from_db()
            self.assertIsNone(self.subdomain.prev_shortname)

    def test_patch_renames_the_same_way_as_put(self, _send_mail, _template):
        self.client.force_login(self.admin)
        response = self.patch({'shortname': 'cse-new'})
        self.assertEqual(response.status_code, 200)
        self.subdomain.refresh_from_db()
        self.assertEqual(self.subdomain.shortname, 'cse-new')
        self.assertEqual(self.subdomain.prev_shortname, 'cse')
        self.assertEqual(self.subdomain.approval_status, PENDING_STATUS)

    def test_patch_validates_the_new_name(self, _send_mail, _template):
        self.client.force_login(self.admin)
        response = self.patch({'shortname': 'sub/dir'})
        self.assertEqual(response.status_code, 400)
        self.subdomain.refresh_from_db()
        self.assertEqual(self.subdomain.shortname, 'cse')


class SubdomainPreviousNameTests(SubdomainRenameTestCase):
    def test_previous_name_follows_the_shortname_pattern(self):
        subdomain = Subdomain(
            folder=self.folder, shortname='cse', prev_shortname='sub/dir', approval_status=PENDING_STATUS
        )
        with self.assertRaises(ValidationError) as raised:
            subdomain.full_clean()
        self.assertIn('prev_shortname', raised.exception.message_dict)

    def test_valid_previous_name_is_carried_over(self):
        self.write('shorturls', 'cse.conf')
        os.makedirs(self.subdomain_dir)
        self.write('subdomains', 'cse.conf')
        Subdomain.objects.create(
            folder=self.folder, shortname='cse-new', prev_shortname='cse', approval_status=APPROVED_STATUS
        )
        self.assertTrue(os.path.exists(os.path.join(self.shorturl_dir, 'cse-new.conf')))
        self.assertFalse(os.path.exists(os.path.join(self.shorturl_dir, 'cse.conf')))
        self.assertTrue(os.path.exists(os.path.join(self.subdomain_dir, 'cse-new.conf')))
        self.assertFalse(os.path.exists(os.path.join(self.subdomain_dir, 'cse.conf')))

    def test_previous_name_outside_the_config_directory_is_skipped(self):
        outside = self.write('outside.conf')
        Subdomain.objects.create(
            folder=self.folder, shortname='cse', prev_shortname='../outside', approval_status=APPROVED_STATUS
        )
        self.assertTrue(os.path.exists(outside))
        self.assertFalse(os.path.exists(os.path.join(self.shorturl_dir, 'cse.conf')))
        self.assertTrue(os.path.exists(os.path.join(self.subdomain_dir, 'cse.conf')))

    def test_previous_name_resolving_outside_the_config_directory_is_skipped(self):
        outside = self.write('outside.conf')
        link = os.path.join(self.shorturl_dir, 'linked.conf')
        os.symlink(outside, link)
        Subdomain.objects.create(
            folder=self.folder, shortname='cse', prev_shortname='linked', approval_status=APPROVED_STATUS
        )
        self.assertTrue(os.path.exists(outside))
        self.assertTrue(os.path.islink(link))
        self.assertFalse(os.path.exists(os.path.join(self.shorturl_dir, 'cse.conf')))

    def test_name_outside_the_config_directory_is_not_written_or_removed(self):
        outside = self.write('outside.conf')
        with open(outside) as handle:
            original = handle.read()
        subdomain = Subdomain.objects.create(
            folder=self.folder, shortname='../outside', approval_status=APPROVED_STATUS
        )
        with open(outside) as handle:
            self.assertEqual(handle.read(), original)
        subdomain.delete()
        self.assertTrue(os.path.exists(outside))
