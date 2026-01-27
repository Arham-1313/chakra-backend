from django.db import models

from filemanager.models import Folder
from generator.models import XMLPage


class Footer(models.Model):
    """
    Model to store custom footer configuration per folder.
    If a folder doesn't have a Footer entry, the system falls back to the default footer.
    """

    folder = models.OneToOneField(
        Folder,
        on_delete=models.CASCADE,
        related_name='footer'
    )
    contact_name = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Custom contact person name for the department"
    )
    contact_phone = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Custom contact phone number"
    )
    contact_email = models.EmailField(
        blank=True,
        null=True,
        help_text="Custom contact email address"
    )

    class Meta:
        app_label = "generator"

    def __str__(self):
        return f"Footer: {self.folder.folder_name}"

    @staticmethod
    def get_footer_config(xml_page_id):
        """
        This function takes an XMLPage Id as parameter.
        It walks up the folder hierarchy to find the nearest Footer config.
        Returns a dict with footer config or None if no custom config exists.
        """
        import logging
        logger = logging.getLogger(__name__)

        try:
            xml_page = XMLPage.objects.get(id=xml_page_id)
        except XMLPage.DoesNotExist:
            logger.warning(f"XMLPage with id {xml_page_id} does not exist")
            return None
        except Exception as e:
            logger.error(f"Error getting XMLPage with id {xml_page_id}: {e}", exc_info=True)
            return None

        try:
            folder = xml_page.get_folder
            if folder is None:
                logger.warning(f"XMLPage {xml_page_id} has no associated folder (both file and draft_file are None)")
                return None

            while folder is not None:
                try:
                    footer = Footer.objects.get(folder=folder)
                    return {
                        'contact_name': footer.contact_name,
                        'contact_phone': footer.contact_phone,
                        'contact_email': footer.contact_email,
                    }
                except Footer.DoesNotExist:
                    folder = folder.parent
                except Exception as e:
                    logger.error(f"Error getting Footer for folder {folder.id if folder else None}: {e}", exc_info=True)
                    folder = folder.parent if folder else None

        except Exception as e:
            logger.error(f"Error walking folder hierarchy for xml_page_id {xml_page_id}: {e}", exc_info=True)
            return None

        return None

    @staticmethod
    def get_footer_config_by_folder(folder_id):
        """
        Get footer config by folder ID, walking up the hierarchy.
        """
        try:
            folder = Folder.objects.get(id=folder_id)
        except Folder.DoesNotExist:
            return None

        while folder is not None:
            try:
                footer = Footer.objects.get(folder=folder)
                return {
                    'contact_name': footer.contact_name,
                    'contact_phone': footer.contact_phone,
                    'contact_email': footer.contact_email,
                }
            except Footer.DoesNotExist:
                folder = folder.parent

        return None
