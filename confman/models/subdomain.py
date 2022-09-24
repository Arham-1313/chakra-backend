from django.db import models
from django.db.models.signals import post_save, pre_delete
from confman.constants import APPROVAL_STATUS_TYPES
from confman.signals.josh_folder_update import create_josh_config
from confman.signals.subdomain import create_subdomain_configuration, delete_subdomain_configuration
from generator.constants import XML_FOLDER
# uniqueness of shortname, and homepage should not be null for dept-subdomains


class Subdomain(models.Model):
    """
    A model storing the mapping between directory paths and subdomains
    """

    # iitr.ac.in should be the domain set primarily for the XML pk
    folder = models.ForeignKey(
        to="filemanager.Folder",
        related_name='subdomains',
        on_delete=models.CASCADE,
    )
    # unique + editable
    shortname = models.CharField(
        max_length=100,
        blank=False,
        null=False,
        unique=True
    )

    homepage = models.ForeignKey(
        to="generator.XMLPage",
        related_name='subdomains',
        on_delete=models.SET_NULL,
        null=True
    )

    approval_status = models.CharField(
        max_length=3, choices=APPROVAL_STATUS_TYPES)

    requesting_person = models.ForeignKey(
        to="chakra_auth.ChakraUser", on_delete=models.SET_NULL, null=True, related_name='subdomains')

    prev_shortname = models.CharField(
        max_length=100,
        blank=False,
        null=True,
    )

    @property
    def subdomain(self):
        return self.shortname + ".iitr.ac.in"

    class Meta:
        app_label = "confman"


def remove_shorturls(sender, instance, **kwargs):
    from filemanager.models import Folder
    qs = instance.subdomain_shorturls.all()
    xml_folder = Folder.objects.get(parent=None, folder_name=XML_FOLDER)
    if instance.folder == xml_folder and qs.exists():
        qs.delete()


post_save.connect(create_subdomain_configuration, sender=Subdomain)
post_save.connect(create_josh_config, sender=Subdomain)
pre_delete.connect(remove_shorturls, sender=Subdomain)
pre_delete.connect(delete_subdomain_configuration, sender=Subdomain)
