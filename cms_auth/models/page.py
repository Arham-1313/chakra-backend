from django.db import models
from cms_auth.utils.validators import PATH_FILE_REGEX


class Page(models.Model):
    """
    Pages abstracted into the Page model with the fields 
    essential for regulating permissions on different pages.
    """
    path = models.CharField(max_length=1000, validators=[PATH_FILE_REGEX])
    short_url = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        app_label = "cms_auth"
