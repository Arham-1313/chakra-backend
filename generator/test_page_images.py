import os
import shutil
from hashlib import sha256
from unittest.mock import patch

from django.conf import settings
from django.contrib.contenttypes.models import ContentType
from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APITestCase

from chakra_auth.constants import NODE_MAINTAINER, PAGE_MAINTAINER
from chakra_auth.models import ChakraUser, Permission
from filemanager.models import Folder
from filemanager.utils.file import create_file
from generator.models import Page, XMLPage
from generator.utils.images import page_images

LOCMEM = {'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'}}
OLD_PREFIX = sha256(b'6776').hexdigest()  # images saved while the page had another pk


def grant(target, role, model):
    user = ChakraUser.objects.create(username='editor', email='editor@iitr.ac.in')
    Permission.objects.create(
        user=user, content_type=ContentType.objects.get_for_model(model), object_id=target.pk, role=role
    )
    return user


class PageImagesTestMixin:
    """A published page whose XML references an image saved under an older pk."""

    def setUp(self):
        cache.clear()
        self.xml_folder = Folder.objects.create(folder_name='ECE', parent=Folder.objects.create(folder_name='XML'))
        self.html_folder = Folder.objects.create(folder_name='ECE', parent=Folder.objects.create(folder_name='HTML'))
        self.xml_assets = os.path.join(self.xml_folder.path, 'assets')
        self.html_assets = os.path.join(self.html_folder.path, 'assets')
        self.preview_dir = os.path.join(settings.PERSONAL_ROOT, 'preview')
        for path in (self.xml_assets, self.html_assets, self.preview_dir):
            os.makedirs(path, exist_ok=True)

        self.page = XMLPage.objects.create(
            title='Home',
            file=create_file(parent_folder=self.xml_folder, file_name='Home.xml'),
            page=Page.objects.create(file=create_file(parent_folder=self.html_folder, file_name='Home.html')),
        )
        self.own = sha256(str(self.page.pk).encode()).hexdigest() + '_new.webp'
        self.old = OLD_PREFIX + '_head image.jpg'
        for name in (self.own, self.old, 'unrelated.png'):
            self.write(os.path.join(self.xml_assets, name), b'img')
        body = f'<Image src="./assets/{self.old}"/><Image src="./assets/../../secret.txt"/>'
        self.write(self.page.file.path, f'<HTML><Body>{body}</Body></HTML>'.encode())

    def tearDown(self):
        cache.clear()
        if '/tmp/' in settings.PERSONAL_ROOT or settings.PERSONAL_ROOT.startswith('/var/folders'):
            for item in os.listdir(settings.PERSONAL_ROOT):
                path = os.path.join(settings.PERSONAL_ROOT, item)
                shutil.rmtree(path, ignore_errors=True) if os.path.isdir(path) else os.remove(path)

    @staticmethod
    def write(path, data):
        with open(path, 'wb') as handle:
            handle.write(data)


class PageImagesHelperTests(PageImagesTestMixin, APITestCase):
    def test_lists_own_and_referenced_images_only(self):
        self.assertEqual(page_images(self.page.file.path, self.xml_assets, self.page.pk), {self.own, self.old})

    def test_unreadable_xml_falls_back_to_own_images(self):
        self.write(self.page.file.path, b'<HTML>')
        self.assertEqual(page_images(self.page.file.path, self.xml_assets, self.page.pk), {self.own})

    def test_missing_assets_folder_lists_nothing(self):
        shutil.rmtree(self.xml_assets)
        self.assertEqual(page_images(self.page.file.path, self.xml_assets, self.page.pk), set())


@override_settings(CACHES=LOCMEM)
class PreviewReferencedImageTests(PageImagesTestMixin, APITestCase):
    def setUp(self):
        super().setUp()
        patcher = patch('generator.views.preview.PREVIEW_IMAGE_PATH', self.preview_dir)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.client.force_authenticate(user=grant(self.page, PAGE_MAINTAINER, XMLPage))

    @patch('generator.views.preview.generate_html', return_value=b'<html>hi</html>')
    def test_preview_copies_images_saved_under_an_older_pk(self, _generate):
        self.client.get('/generator/preview/', {'xml_page_pk': self.page.pk})

        self.assertEqual(sorted(os.listdir(self.preview_dir)), sorted([self.own, self.old]))


class ImageListReferencedImageTests(PageImagesTestMixin, APITestCase):
    def setUp(self):
        super().setUp()
        self.client.force_authenticate(user=grant(self.page, PAGE_MAINTAINER, XMLPage))

    def listed(self):
        response = self.client.get('/generator/image/', {'xml_page_pk': self.page.pk})
        return sorted(image['value'] for image in response.data['images'])

    def test_editor_lists_images_saved_under_an_older_pk(self):
        self.assertEqual(self.listed(), sorted(f'./assets/{name}' for name in (self.own, self.old)))

    def test_editor_labels_a_referenced_image_without_a_pk_prefix(self):
        self.write(self.page.file.path, b'<HTML><Body><Image src="./assets/unrelated.png"/></Body></HTML>')
        response = self.client.get('/generator/image/', {'xml_page_pk': self.page.pk})

        self.assertIn('unrelated.png', [image['label'] for image in response.data['images']])

    def test_editor_lists_images_referenced_by_the_draft(self):
        self.page.draft_file = create_file(parent_folder=self.xml_folder, file_name='Home.xml.draft')
        self.page.save()
        self.write(self.page.draft_file.path, b'<HTML><Body/></HTML>')

        self.assertEqual(self.listed(), [f'./assets/{self.own}'])


class HindiCopyReferencedImageTests(PageImagesTestMixin, APITestCase):
    def setUp(self):
        super().setUp()
        hindi = Folder.objects.create(folder_name='Hindi', parent=self.xml_folder.parent)
        self.hindi_assets = os.path.join(Folder.objects.create(folder_name='ECE', parent=hindi).path, 'assets')
        self.client.force_authenticate(user=grant(self.xml_folder, NODE_MAINTAINER, Folder))

    @patch('generator.views.xmlpage.write_xml_hindi')
    def test_hindi_copy_takes_images_saved_under_an_older_pk(self, _write):
        self.client.post(f'/generator/xml_pages/{self.page.pk}/convert_hindi/')

        self.assertEqual(sorted(os.listdir(self.hindi_assets)), sorted([self.own, self.old]))


class PublishReferencedImageTests(PageImagesTestMixin, APITestCase):
    @patch('generator.models.page.generate_html')
    @patch.object(XMLPage, '_queue_search_indexing')
    def test_publish_copies_images_saved_under_an_older_pk(self, _index, _generate):
        ok, msg = self.page.publish(republish=True)

        self.assertTrue(ok, msg)
        self.assertEqual(sorted(os.listdir(self.html_assets)), sorted([self.own, self.old]))
