from django.db import models
from cms_auth.utils.validators import PATH_FILE_REGEX


class Page(models.Model):
    """
    Pages abstracted into the Page model with the fields 
    essential for regulating permissions on different pages.
    """
    path = models.CharField(max_length=1000, validators=[PATH_FILE_REGEX], unique=True)
    short_url = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        app_label = "cms_auth"

    def __str__(self):
        """
        Return the string representation of the model
        :return: the string representation of the model
        """

        return f"{self.pk}--{self.path} | {self.short_url}"


class XMLPage(models.Model):
    """
    This models will store the path to the XML file of
    Page. page be none if the Page is not published.
    """

    path = models.CharField(max_length=1000, validators=[PATH_FILE_REGEX], unique=True)
    page = models.OneToOneField(Page, on_delete=models.CASCADE, blank=True, null=True, related_name="xml_page")

    def __str__(self):
        """
        Return the string representation of the model
        :return: the string representation of the model
        """

        return f"{self.pk}--{self.path}"
    class Meta:
        app_label = "cms_auth"
