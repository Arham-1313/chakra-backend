import fnmatch
import logging
import os
import shutil
import tempfile
import time
from contextlib import contextmanager

logger = logging.getLogger(__name__)


@contextmanager
def chakra_temp_directory(prefix='chakra_'):
    """
    Context manager that creates a temporary directory and ensures it is deleted
    upon exit.
    """
    with tempfile.TemporaryDirectory(prefix=prefix) as temp_dir:
        yield temp_dir


def cleanup_old_temp_files(directory='/tmp', days=1, patterns=None):
    """
    Cleans up temporary files and directories older than the specified number of
    days when their names match one of the provided shell-style patterns.
    """
    if not isinstance(days, (int, float)) or days <= 0:
        raise ValueError('days must be a positive number')

    cutoff_time = time.time() - (days * 86400)
    patterns = patterns or ('chakra_*',)
    results = {'deleted': 0, 'failed': 0, 'skipped': 0}

    if not os.path.exists(directory):
        return results

    try:
        for item in os.listdir(directory):
            item_path = os.path.join(directory, item)

            if not any(fnmatch.fnmatch(item, pattern) for pattern in patterns):
                results['skipped'] += 1
                continue

            try:
                item_stat = os.lstat(item_path)
                item_mtime = item_stat.st_mtime
                if item_mtime >= cutoff_time:
                    results['skipped'] += 1
                    continue

                if os.path.islink(item_path):
                    os.unlink(item_path)
                    results['deleted'] += 1
                elif os.path.isdir(item_path):
                    shutil.rmtree(item_path)
                    results['deleted'] += 1
                elif os.path.isfile(item_path):
                    os.remove(item_path)
                    results['deleted'] += 1
                else:
                    results['skipped'] += 1
            except OSError as exc:
                results['failed'] += 1
                logger.warning('Failed to clean up temp entry %s: %s', item_path, exc)
    except (OSError, IOError) as exc:
        logger.warning('Failed to list temp directory %s: %s', directory, exc)
        raise

    return results
