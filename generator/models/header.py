from django.db import models

from filemanager.models import Folder
from generator.models.page import XMLPage


class Header(models.Model):
    folder = models.OneToOneField(Folder, on_delete=models.CASCADE)
    header_url = models.URLField(null=False)

    class Meta:
        app_label = 'generator'

    def __str__(self):
        return f'Header: {self.folder.folder_name}: {self.header_url}'

    @staticmethod
    def get_header(xml_page_id):
        """
        This function takes a XMLPage Id as parameter
        It then returns the header for the xml_page
        """

        try:
            xml_page = XMLPage.objects.get(id=xml_page_id)
        except XMLPage.DoesNotExist:
            return None

        folder = xml_page.get_folder
        while folder is not None:
            try:
                header = Header.objects.get(folder=folder)
                return header.header_url
            except Header.DoesNotExist:
                folder = folder.parent

        return None
