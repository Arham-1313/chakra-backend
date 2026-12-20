from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.db.models.signals import post_save, pre_delete

from confman.constants import APPROVAL_STATUS_TYPES, IITR_SHORTNAME, SHORTNAME_MESSAGE, SHORTNAME_PATTERN
from confman.signals.subdomain import create_subdomain_configuration, delete_subdomain_configuration
from generator.constants import XML_FOLDER

# uniqueness of shortname, and homepage should not be null for dept-subdomains


class Subdomain(models.Model):
    """
    A model storing the mapping between directory paths and subdomains
    """

    # iitr.ac.in should be the domain set primarily for the XML pk
    folder = models.ForeignKey(
        to='filemanager.Folder',
        related_name='subdomains',
        on_delete=models.CASCADE,
    )
    # unique + editable
    shortname = models.CharField(
        max_length=100,
        blank=False,
        null=False,
        unique=True,
        validators=[RegexValidator(SHORTNAME_PATTERN, SHORTNAME_MESSAGE)],
    )

    homepage = models.ForeignKey(
        to='generator.XMLPage', related_name='subdomains', on_delete=models.SET_NULL, null=True
    )

    approval_status = models.CharField(max_length=3, choices=APPROVAL_STATUS_TYPES)

    requesting_person = models.ForeignKey(
        to='chakra_auth.ChakraUser', on_delete=models.SET_NULL, null=True, related_name='subdomains'
    )

    prev_shortname = models.CharField(
        max_length=100,
        blank=False,
        null=True,
        validators=[RegexValidator(SHORTNAME_PATTERN, SHORTNAME_MESSAGE)],
    )
    rejection_reason = models.CharField(max_length=500, null=True, blank=True)

    @property
    def subdomain(self):
        if self.shortname == IITR_SHORTNAME:
            return self.shortname + '.ac.in'
        return self.shortname + '.iitr.ac.in'

    def __str__(self):
        return f'id:{self.id}, shortname: {self.shortname}, status: {self.approval_status}'

    class Meta:
        app_label = 'confman'


def prevent_base_domain_remove(sender, instance, **kwargs):
    from filemanager.models import Folder

    xml_folder = Folder.objects.get(parent=None, folder_name=XML_FOLDER)
    if instance.folder == xml_folder:
        raise ValidationError({'error': "Can't delete base subdomain"})


post_save.connect(create_subdomain_configuration, sender=Subdomain)
pre_delete.connect(prevent_base_domain_remove, sender=Subdomain)
pre_delete.connect(delete_subdomain_configuration, sender=Subdomain)
