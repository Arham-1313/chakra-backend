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
        try:
            xml_page = XMLPage.objects.get(id=xml_page_id)
        except XMLPage.DoesNotExist:
            return None

        folder = xml_page.get_folder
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
