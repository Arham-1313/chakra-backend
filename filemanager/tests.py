import os
import tempfile
import zipfile

from django.test import SimpleTestCase

from filemanager.views.file import _extract_safe_zip_member, _get_safe_zip_member_path


class ZipSafetyTests(SimpleTestCase):
    def test_safe_zip_member_path_blocks_traversal(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            self.assertIsNone(_get_safe_zip_member_path(temp_dir, '../escape.txt'))
            self.assertIsNone(_get_safe_zip_member_path(temp_dir, '/absolute/path.txt'))
            self.assertIsNone(_get_safe_zip_member_path(temp_dir, 'C:/windows/path.txt'))
            self.assertIsNone(_get_safe_zip_member_path(temp_dir, ''))
            self.assertEqual(
                _get_safe_zip_member_path(temp_dir, 'safe/nested.txt'),
                os.path.join(temp_dir, 'safe', 'nested.txt'),
            )

    def test_safe_zip_member_extraction_stays_inside_target_dir(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            extract_dir = os.path.join(temp_dir, 'extract')
            os.mkdir(extract_dir)
            outside_file = os.path.join(temp_dir, 'escape.txt')
            safe_file = os.path.join(extract_dir, 'safe', 'nested.txt')

            zip_path = os.path.join(temp_dir, 'payload.zip')
            with zipfile.ZipFile(zip_path, 'w') as zip_ref:
                zip_ref.writestr('../escape.txt', 'malicious')
                zip_ref.writestr('safe/nested.txt', 'safe')

            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                self.assertIsNone(_extract_safe_zip_member(zip_ref, zip_ref.getinfo('../escape.txt'), extract_dir))
                self.assertEqual(
                    _extract_safe_zip_member(zip_ref, zip_ref.getinfo('safe/nested.txt'), extract_dir),
                    safe_file,
                )

            self.assertFalse(os.path.exists(outside_file))
            self.assertFalse(os.path.exists(os.path.join(extract_dir, 'escape.txt')))
            self.assertTrue(os.path.exists(safe_file))
