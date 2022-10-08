from django.db import models
from confman.constants import APPROVAL_STATUS_TYPES, URL_TYPES
from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db.models.signals import post_save, post_delete

from confman.signals.short_url import create_shorturl_configuration
from confman.signals.josh_folder_update import create_josh_config


class Shorturl(models.Model):
    """
    A model storing the mapping between webpages and shortUrls
    """
    object_id = models.PositiveIntegerField(null=True)
    content_object = GenericForeignKey()
    content_type = models.ForeignKey(
        ContentType, on_delete=models.CASCADE, related_name="chakra_shorturls", null=True)

    url_type = models.CharField(max_length=4, choices=URL_TYPES, null=True)
    requesting_person = models.ForeignKey(
        to="chakra_auth.ChakraUser",
        related_name='shortUrls',
        on_delete=models.SET_NULL,
        null=True
    )

    shorturl = models.CharField(
        max_length=100,
        blank=False,
        null=False,
        unique=True
    )
    approval_status = models.CharField(
        max_length=3, choices=APPROVAL_STATUS_TYPES)
    subdomains = models.ManyToManyField(
        to="confman.Subdomain", related_name="subdomain_shorturls", blank=True)

    def __str__(self):
        return f"id:{self.id}, shorturl: {self.shorturl}, status: {self.approval_status}"
    
    @property
    def url(self):
        return f"https://iitr.ac.in/{self.shorturl}"

    class Meta:
        app_label = "confman"


post_save.connect(create_shorturl_configuration, sender=Shorturl)
post_delete.connect(create_shorturl_configuration, sender=Shorturl)
