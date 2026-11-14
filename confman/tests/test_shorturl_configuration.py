import os
import shutil
import tempfile
from unittest import mock

from django.contrib.contenttypes.models import ContentType
from django.core.files.base import ContentFile
from django.test import TestCase, override_settings

from confman.constants import APPROVED_STATUS, FACULTY_SHORT_URL
from confman.models import Shorturl, Subdomain
from confman.signals.short_url import create_shorturl_configuration
from filemanager.models import File, Folder
from generator.models import Page, XMLPage


class ShorturlConfigurationTests(TestCase):
    def setUp(self):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        override = override_settings(PERSONAL_ROOT=root)
        override.enable()
        self.addCleanup(override.disable)
        patcher = mock.patch('confman.signals.short_url.SHORT_URL_DIR', root)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.root = root
        delay = mock.patch.object(create_shorturl_configuration, 'delay')
        delay.start()
        self.addCleanup(delay.stop)

        self.folder = Folder.objects.create(folder_name='Dept')
        self.published = self.make_page('published.xml', 'dept-published', publish=True)
        self.unpublished = self.make_page('unpublished.xml', 'dept-unpublished', publish=False)
        with mock.patch('confman.models.subdomain.create_subdomain_configuration'):
            self.subdomain = Subdomain.objects.create(
                folder=self.folder,
                shortname='dept',
                homepage=self.published,
                approval_status=APPROVED_STATUS,
                requesting_person=None,
            )
        for page in (self.published, self.unpublished):
            self.subdomain.subdomain_shorturls.add(*page.shorturl.all())

    def make_file(self, name):
        file = File(file_name=name, folder=self.folder)
        file.upload.save(name, ContentFile(b'<page/>'), save=False)
        file.save(overide=True)
        return file

    def make_page(self, name, shorturl, publish):
        page = XMLPage.objects.create(title=name, file=self.make_file(name))
        if publish:
            page.page = Page.objects.create(file=self.make_file(name.replace('.xml', '.html')))
            page.save()
        Shorturl.objects.create(
            object_id=page.pk,
            content_type=ContentType.objects.get_for_model(XMLPage),
            url_type=FACULTY_SHORT_URL,
            shorturl=shorturl,
            approval_status=APPROVED_STATUS,
        )
        return page

    def test_unpublished_page_is_skipped(self):
        create_shorturl_configuration()
        with open(os.path.join(self.root, 'dept.conf')) as f:
            configuration = f.read()
        self.assertIn('dept-published', configuration)
        self.assertNotIn('dept-unpublished', configuration)
