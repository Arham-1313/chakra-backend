from django.db import models
from confman.constants import APPROVAL_STATUS_TYPES, URL_TYPES
from generator.models import XMLPage
from chakra_auth.models import ChakraUser
from confman.models import Subdomain
from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType


class Shorturl(models.Model):
    """
    A model storing the mapping between webpages and shortUrls
    """
    object_id = models.PositiveIntegerField(null=True)
    content_object = GenericForeignKey()
    url_type = models.CharField(max_length=3, choices=URL_TYPES)
    requesting_person = models.ForeignKey(
        to=ChakraUser,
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
        Subdomain, related_name="subdomain_shorturls")

    class Meta:
        app_label = "confman"


@receiver(pre_save, sender=Shorturl)
def check_shorturl_requirement(sender, instance, **kwargs):
    if instance.subdomains.count() == 0:
        raise "shorturl should have atleast 1 subdomain, atleast on the base iitr website"

# email to kaushik sir, at each sub domain request
