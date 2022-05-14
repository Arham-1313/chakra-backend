from django.db import models
from confman.constants import URL_TYPES


class Shorturl(models.Model):
    """
    A model storing the mapping between webpages and shortUrls
    """
    path = models.ForeignKey(
        to=File,
        related_name='shortUrls',
        on_delete=models.CASCADE,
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
