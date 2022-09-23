from django.db import models
from confman.constants import APPROVAL_STATUS_TYPES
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

    @property
    def subdomain(self):
        return self.shortname + ".iitr.ac.in"

    class Meta:
        app_label = "confman"
