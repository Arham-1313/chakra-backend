from django.db import models
from filemanager.models import Folder


class Subdomain(models.Model):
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
    folder = models.ForeignKey(
        to=Folder,
        related_name='subdomains',
        on_delete=models.CASCADE,
    )

    shortname = models.CharField(
        max_length=100,
        blank=False,
        null=False,
        unique=True
    )

    homepage=models.CharField(
        max_length=1000,
        default="index.html"
    )

    isApproved = models.BooleanField(
        default=False
    )

    class Meta:
        app_label = "confman"
