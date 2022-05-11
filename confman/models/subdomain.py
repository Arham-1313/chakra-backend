from django.db import models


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
    directory_path = models.CharField(
        max_length=1000,
        blank=False,
        null=False,
    )

    subdomain = models.CharField(
        max_length=100,
        blank=False,
        null=False,
        unique=True
    )

    isApproved = models.BooleanField(
        default=False
    )

    class Meta:
        app_label = "confman"
