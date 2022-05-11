from django.db import models
from confman.constants import URL_TYPES

class Shorturl(models.Model):
    """
    A model storing the mapping between directory paths and subdomains

    Attributes
    ----------
    directory_path : CharField
        A field storing the directory path
    subdomain : CharField
        A field storing the corresponding subdomain
    isApproved : BooleanField
        A boolean field indicating if the subdomain the corresponding tuple is approved
    """
    path = models.CharField(
        max_length=1000,
        blank=False,
        null=False,
    )

    shorturl = models.CharField(
        max_length=100,
        blank=False,
        null=False,
        unique=True
    )
    url_type = models.CharField(max_length=3, choices=URL_TYPES)

    class Meta:
        app_label = "confman"
