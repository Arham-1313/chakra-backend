from urllib.parse import urlparse, urlunparse

from django.db import models
from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db.models.signals import post_save, post_delete

from confman.constants import APPROVAL_STATUS_TYPES, URL_TYPES, IITR_SHORTNAME,REQUEST_FROM_CHOICES
from confman.signals.short_url import schedule_shorturlconf_create
from confman.signals.josh_folder_update import create_josh_config
from chakra_backend.settings import IITR_BASE_WEBSITE


class Shorturl(models.Model):
    """
    A model storing the mapping between webpages and shortUrls
    """
    object_id = models.PositiveIntegerField(null=True, blank=True)
    content_object = GenericForeignKey()
    content_type = models.ForeignKey(
        ContentType, on_delete=models.CASCADE, related_name="chakra_shorturls", null=True, blank=True)

    url_type = models.CharField(max_length=4, choices=URL_TYPES, null=True, blank=True)
    requesting_person = models.ForeignKey(
        to="chakra_auth.ChakraUser",
        related_name='shortUrls',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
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
    rejection_reason=models.CharField(
        max_length=500,null=True,blank=True
    )
    request_from=models.CharField(
        max_length=10,choices=REQUEST_FROM_CHOICES
    )

    def __str__(self):
        return f"id:{self.id}, shorturl: {self.shorturl}, status: {self.approval_status}"

    @property
    def url(self):
        return f"{IITR_BASE_WEBSITE}/{self.shorturl}"

    @property
    def all_urls(self):
        base_website = urlparse(IITR_BASE_WEBSITE)
        shortnames = self.subdomains.all().values_list('shortname', flat=True)
        urls = []
        for shortname in shortnames:
            if shortname == IITR_SHORTNAME:
                urls.append(f"{IITR_BASE_WEBSITE}/{self.shorturl}")
            else:
                urls.append(
                    f"https://{shortname}.{base_website.netloc}/{self.shorturl}")
        return urls

    class Meta:
        app_label = "confman"


post_save.connect(schedule_shorturlconf_create, sender=Shorturl)
post_delete.connect(schedule_shorturlconf_create, sender=Shorturl)
