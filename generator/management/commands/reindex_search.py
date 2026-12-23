from django.core.management.base import BaseCommand, CommandError

from filemanager.models import Folder
from filemanager.utils.folder import get_folder_from_path
from generator.models import XMLPage
from generator.utils import search
from generator.utils.search_pages import pages_under


class Command(BaseCommand):
    help = 'Reindex published XML pages. Use --new-index for a full rebuild and atomic alias switch.'

    def add_arguments(self, parser):
        scope = parser.add_mutually_exclusive_group()
        scope.add_argument('--folder', help='Only update a subtree, for example XML/CSE')
        scope.add_argument('--new-index', help='Build a fresh index, for example xmlpages-000002')
        parser.add_argument('--dry-run', action='store_true', help='Count pages without contacting Elasticsearch')

    def handle(self, *args, **options):
        folder = options['folder']
        target = options['new_index']
        dry_run = options['dry_run']
        pages = XMLPage.objects.all()
        if target is not None and (not target or folder is not None):
            raise CommandError('A new index requires a name and a full rebuild')
        if folder is not None:
            try:
                root = get_folder_from_path(folder)
            except (Folder.DoesNotExist, Folder.MultipleObjectsReturned) as exc:
                raise CommandError(f'Cannot resolve folder: {folder}') from exc
            if root is None:
                raise CommandError('Provide a folder path')
            pages = pages_under(root)

        if target and not dry_run:
            indices = search._client().indices
            if indices.exists(index=target):
                raise CommandError(f'Index already exists: {target}')
            previous = indices.get_alias(name=search.INDEX_NAME)
            indices.create(index=target, **search.INDEX_CONFIG)

        indexed = skipped = failed = 0
        for page in pages.select_related('file__folder').order_by('pk').iterator():
            if page.file_id is None:
                skipped += 1
                continue
            try:
                if not dry_run:
                    search.add(page, index=target or search.INDEX_NAME)
                indexed += 1
            except Exception as exc:
                failed += 1
                self.stderr.write(f'Page {page.pk}: {exc}')

        label = 'would index' if dry_run else 'indexed'
        self.stdout.write(f'{label}: {indexed}, skipped: {skipped}, failed: {failed}')
        if failed:
            raise CommandError('Some pages failed to index. The search alias has not changed.')
        if target and not dry_run:
            refresh = indices.refresh(index=target)
            if refresh['_shards']['failed']:
                raise CommandError('Refresh failed. The search alias has not changed.')
            actions = [{'remove': {'index': name, 'alias': search.INDEX_NAME, 'must_exist': True}} for name in previous]
            actions.append({'add': {'index': target, 'alias': search.INDEX_NAME}})
            indices.update_aliases(actions=actions)
            self.stdout.write(f'{search.INDEX_NAME} now points to {target}')
