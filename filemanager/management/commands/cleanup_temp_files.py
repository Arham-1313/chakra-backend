from django.core.management.base import BaseCommand, CommandError

from filemanager.utils.temp_manager import cleanup_old_temp_files


class Command(BaseCommand):
    help = 'Clean up old Chakra temporary files and directories from /tmp'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=1,
            help='Remove temporary files older than this many days (default: 1)',
        )
        parser.add_argument(
            '--patterns',
            nargs='+',
            default=['chakra_*'],
            help='Cleanup files/directories matching these shell-style patterns',
        )
        parser.add_argument(
            '--directory',
            type=str,
            default='/tmp',
            help='Directory to clean (default: /tmp)',
        )

    def handle(self, *args, **options):
        days = options['days']
        patterns = options['patterns']
        directory = options['directory']

        if days <= 0:
            raise CommandError('--days must be a positive integer')

        self.stdout.write(
            self.style.WARNING(f'Cleaning up {directory}: entries matching {patterns} older than {days} day(s)...')
        )

        results = cleanup_old_temp_files(directory=directory, days=days, patterns=patterns)

        if results['failed']:
            self.stdout.write(
                self.style.WARNING(
                    'Cleanup completed with failures: '
                    f'{results["deleted"]} deleted, {results["failed"]} failed, {results["skipped"]} skipped'
                )
            )
            return

        self.stdout.write(
            self.style.SUCCESS(
                f'Cleanup completed successfully: {results["deleted"]} deleted, {results["skipped"]} skipped'
            )
        )
