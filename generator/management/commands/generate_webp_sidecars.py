import os

from django.core.management.base import BaseCommand, CommandError

from chakra_backend.settings import PERSONAL_ROOT
from generator.utils.images import is_convertible, to_webp

ASSETS_DIR = 'assets'
SIDECAR_SUFFIX = '.webp'


def find_images(root):
    """Yield every convertible image under any assets/ directory below root."""
    for dirpath, _, filenames in os.walk(root):
        if os.path.basename(dirpath) != ASSETS_DIR:
            continue
        for name in filenames:
            if is_convertible(name):
                yield os.path.join(dirpath, name)


def is_current(source, sidecar):
    try:
        return os.stat(sidecar).st_mtime_ns >= os.stat(source).st_mtime_ns
    except OSError:
        return False


class Command(BaseCommand):
    help = 'Write a <name>.png.webp sidecar next to every PNG/JPEG under assets/, for nginx to serve by Accept header'

    def add_arguments(self, parser):
        parser.add_argument(
            '--root',
            default=PERSONAL_ROOT,
            help=f'Directory tree to walk (default: {PERSONAL_ROOT})',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Report what would be written without touching the filesystem',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Rewrite sidecars that are already up to date',
        )

    def handle(self, *args, **options):
        root = options['root']
        dry_run = options['dry_run']

        if not os.path.isdir(root):
            raise CommandError(f'{root} is not a directory')

        written = skipped = failed = 0
        saved = 0

        for source in find_images(root):
            sidecar = source + SIDECAR_SUFFIX
            if not options['force'] and is_current(source, sidecar):
                skipped += 1
                continue

            try:
                payload = to_webp(source)
            except Exception as e:
                self.stderr.write(f'{source}: {e}')
                failed += 1
                continue

            original_size = os.path.getsize(source)
            # A sidecar no smaller than the original would only cost a round trip.
            if payload is None or len(payload) >= original_size:
                skipped += 1
                continue

            if not dry_run:
                # Write then rename so nginx never sees a partial sidecar.
                temporary = sidecar + '.tmp'
                with open(temporary, 'wb') as handle:
                    handle.write(payload)
                os.replace(temporary, sidecar)

            written += 1
            saved += original_size - len(payload)

        prefix = 'Would write' if dry_run else 'Wrote'
        summary = f'{prefix} {written} sidecars ({saved / 1048576:.1f} MB saved), skipped {skipped}, failed {failed}'
        style = self.style.WARNING if failed else self.style.SUCCESS
        self.stdout.write(style(summary))
