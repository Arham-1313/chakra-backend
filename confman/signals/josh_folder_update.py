import logging
import os
from string import Template

from django.apps import apps
from django.db.models.signals import post_save
from django.dispatch import receiver

try:
    from confman.config import JOSHURL_TEMPLATE, SHORT_URL_DIR
except ModuleNotFoundError:
    from confman.config_defaults import JOSHURL_TEMPLATE, SHORT_URL_DIR
from generator.constants import JOSH_USER_FOLDER

logger = logging.getLogger(__name__)


@receiver(post_save, sender='filemanager.Folder')
def create_josh_config(sender, instance, **kwargs):
    """Generate josh-route.conf for all JoshUsers folders."""
    try:
        Folder = apps.get_model('filemanager.Folder')

        # Get the JoshUsers root folder
        try:
            josh_folder = Folder.objects.get(parent=None, folder_name=JOSH_USER_FOLDER)
        except Folder.DoesNotExist:
            logger.warning('JoshUsers folder not found, skipping josh config generation')
            return

        # Only process if this folder is a direct child of JoshUsers
        if instance and instance.parent != josh_folder:
            return

        # Verify template file exists
        if not os.path.exists(JOSHURL_TEMPLATE):
            logger.error(f'Template file not found: {JOSHURL_TEMPLATE}')
            return

        # Ensure directory exists
        short_url_conf = f'{SHORT_URL_DIR}/josh-route.conf'
        if not os.path.exists(SHORT_URL_DIR):
            try:
                os.makedirs(SHORT_URL_DIR)
            except Exception as e:
                logger.error(f'Failed to create directory {SHORT_URL_DIR}: {str(e)}')
                return

        # Generate configuration
        try:
            with open(JOSHURL_TEMPLATE, 'r') as template_handle:
                template = template_handle.read()

            t = Template(template=template)
            configuration = ''
            folders = Folder.objects.filter(parent=josh_folder)

            for folder in folders:
                folder_name = folder.folder_name
                configuration += t.substitute(folder_name=folder_name)

            # Write configuration
            with open(short_url_conf, 'w') as f:
                f.write(configuration)

            logger.info(f'Successfully generated josh-route.conf with {len(folders)} folders')

        except Exception as e:
            logger.error(f'Error generating josh config: {str(e)}')

    except Exception as e:
        logger.error(f'Unexpected error in create_josh_config signal: {str(e)}')
