"""Select pages by their published file, even when they also have a newer draft."""

from filemanager.models import Folder
from generator.models import XMLPage


def pages_under(folder):
    ids = {folder.pk}
    level = ids
    while level:
        level = set(Folder.objects.filter(parent_id__in=level).values_list('pk', flat=True)) - ids
        ids.update(level)
    return XMLPage.objects.filter(file__folder_id__in=ids)


def queue_folder_indexing(folder):
    for page in pages_under(folder).only('pk').iterator():
        page._queue_search_indexing()
