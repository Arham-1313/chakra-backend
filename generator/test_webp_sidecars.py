import io
import os
import tempfile
from pathlib import Path
from unittest import mock

from django.core.management import CommandError, call_command
from django.test import SimpleTestCase
from PIL import Image

from generator.test_images import make_animated_gif, make_photo

COMMAND_MODULE = 'generator.management.commands.generate_webp_sidecars'


class GenerateWebpSidecarsTests(SimpleTestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(self._cleanup)
        self.assets = self.root / 'Departments' / 'CSE' / 'assets'
        self.assets.mkdir(parents=True)

    def _cleanup(self):
        import shutil

        shutil.rmtree(self.root, ignore_errors=True)

    def write(self, name, payload=None, directory=None):
        path = (directory or self.assets) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload if payload is not None else make_photo())
        return path

    def run_command(self, **options):
        out = io.StringIO()
        err = io.StringIO()
        call_command('generate_webp_sidecars', root=str(self.root), stdout=out, stderr=err, **options)
        return out.getvalue(), err.getvalue()

    def sidecars(self):
        return sorted(p.name for p in self.assets.iterdir() if p.name.endswith('.webp'))

    def test_writes_a_sidecar_beside_a_png(self):
        source = self.write('hero.png')
        self.run_command()
        sidecar = Path(str(source) + '.webp')
        self.assertTrue(sidecar.exists())
        self.assertEqual(Image.open(sidecar).format, 'WEBP')

    def test_original_is_left_untouched(self):
        source = self.write('hero.png')
        before = source.read_bytes()
        self.run_command()
        self.assertEqual(source.read_bytes(), before)

    def test_sidecar_is_smaller_than_the_original(self):
        source = self.write('hero.png')
        self.run_command()
        self.assertLess(os.path.getsize(str(source) + '.webp'), os.path.getsize(source))

    def test_handles_jpeg_and_uppercase_suffixes(self):
        self.write('a.jpg', make_photo())
        self.write('b.JPEG', make_photo())
        self.run_command()
        self.assertEqual(self.sidecars(), ['a.jpg.webp', 'b.JPEG.webp'])

    def test_ignores_unconvertible_types(self):
        self.write('anim.gif', make_animated_gif())
        self.write('logo.svg', b'<svg/>')
        self.write('already.webp', b'not really')
        self.run_command()
        self.assertEqual(self.sidecars(), ['already.webp'])

    def test_ignores_images_outside_an_assets_directory(self):
        stray = self.write('loose.png', directory=self.root / 'Departments')
        self.run_command()
        self.assertFalse(Path(str(stray) + '.webp').exists())

    def test_covers_images_nested_below_assets(self):
        gallery = self.assets / 'gallery'
        self.write('deep.png', directory=gallery)
        self.run_command()
        self.assertTrue((gallery / 'deep.png.webp').exists())

    def test_covers_images_several_levels_below_assets(self):
        deep = self.assets / 'gallery' / '2019' / 'convocation'
        self.write('x.png', directory=deep)
        self.run_command()
        self.assertTrue((deep / 'x.png.webp').exists())

    def test_walks_every_assets_directory(self):
        other = self.root / 'Departments' / 'ECE' / 'assets'
        self.write('x.png', directory=other)
        self.write('y.png')
        self.run_command()
        self.assertTrue((other / 'x.png.webp').exists())
        self.assertTrue((self.assets / 'y.png.webp').exists())

    def test_dry_run_writes_nothing_but_reports_the_count(self):
        self.write('hero.png')
        out, _ = self.run_command(dry_run=True)
        self.assertEqual(self.sidecars(), [])
        self.assertIn('Would write 1', out)

    def test_reports_what_it_wrote(self):
        self.write('hero.png')
        out, _ = self.run_command()
        self.assertIn('Wrote 1', out)

    def test_skips_a_sidecar_that_is_already_current(self):
        source = self.write('hero.png')
        self.run_command()
        sidecar = Path(str(source) + '.webp')
        stamp = sidecar.stat().st_mtime_ns
        out, _ = self.run_command()
        self.assertEqual(sidecar.stat().st_mtime_ns, stamp)
        self.assertIn('Wrote 0', out)

    def test_regenerates_when_the_original_is_newer(self):
        source = self.write('hero.png')
        self.run_command()
        sidecar = Path(str(source) + '.webp')
        os.utime(sidecar, ns=(0, 0))
        out, _ = self.run_command()
        self.assertIn('Wrote 1', out)
        self.assertGreater(sidecar.stat().st_mtime_ns, 0)

    def test_force_rewrites_a_current_sidecar(self):
        self.write('hero.png')
        self.run_command()
        out, _ = self.run_command(force=True)
        self.assertIn('Wrote 1', out)

    def test_skips_when_webp_would_not_be_smaller(self):
        source = self.write('hero.png')
        bloated = b'x' * (os.path.getsize(source) + 1)
        with mock.patch(f'{COMMAND_MODULE}.to_webp', return_value=bloated):
            out, _ = self.run_command()
        self.assertEqual(self.sidecars(), [])
        self.assertIn('Wrote 0', out)

    def test_skips_an_animated_source(self):
        self.write('hero.png')
        with mock.patch(f'{COMMAND_MODULE}.to_webp', return_value=None):
            out, _ = self.run_command()
        self.assertEqual(self.sidecars(), [])
        self.assertIn('Wrote 0', out)

    def test_a_corrupt_image_is_reported_without_aborting_the_run(self):
        self.write('broken.png', b'not an image')
        self.write('good.png')
        out, err = self.run_command()
        self.assertIn('broken.png', err)
        self.assertIn('failed 1', out)
        self.assertEqual(self.sidecars(), ['good.png.webp'])

    def test_leaves_no_temporary_files_behind(self):
        self.write('hero.png')
        self.run_command()
        self.assertEqual([p.name for p in self.assets.iterdir() if p.name.endswith('.tmp')], [])

    def test_rejects_a_root_that_is_not_a_directory(self):
        with self.assertRaises(CommandError):
            call_command('generate_webp_sidecars', root=str(self.root / 'nope'))
