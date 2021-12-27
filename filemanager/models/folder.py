import os
import uuid
import shutil


from django.db.models.signals import pre_delete
from django.db import models
from django.core.files.storage import FileSystemStorage
from django.conf import settings
from django.db.models import Model
from django.contrib.contenttypes.fields import GenericRelation
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from cms_auth.models import CMSUser, Permission
from cms_generator.settings import PERSONAL_ROOT


class Folder(Model):
    """
    This model holds basic properties of a folder
    """

    folder_name = models.CharField(
        max_length=255,
        blank=True,
    )
    person = models.ManyToManyField(
        CMSUser, related_name='folders', through='cms_auth.Permission')
    root = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        related_name='all_folders',
        on_delete=models.CASCADE,
    )
    parent = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        related_name='folders',
        on_delete=models.CASCADE,
    )

    permissions = GenericRelation(Permission, related_query_name='folders')

    def __str__(self):
        """
        Return the string representation of the model
        :return: the string representation of the model
        """

        return f'{self.folder_name}'

    def get_path(self):
        if self.parent == None:
            return self.folder_name
        return os.path.join(self.parent.get_path(), self.folder_name)

    @property
    def relative_path(self):
        return os.path.join(self.get_path())

    @property
    def path(self):
        return os.path.join(settings.PERSONAL_ROOT, self.get_path())

    def clean(self):
        path = os.path.join(settings.PERSONAL_ROOT, self.get_path())
        if os.path.exists(path):
            raise ValidationError(_('folder with same name already exists'))
        else:
            os.mkdir(path)

    def save(self, *args, **kwargs):
        if kwargs.get('overide') is None:
            self.clean()
            super(Folder, self).save(*args, **kwargs)
        else:
            kwargs.pop('overide', None)
            super(Folder, self).save(*args, **kwargs)


def remove_folder(sender, instance, **kwargs):
    destination = instance.get_path()
    try:
        path = os.path.join(
            PERSONAL_ROOT,
            destination,
        )
        shutil.rmtree(path)
    except FileNotFoundError:
        pass
    except OSError:
        pass


pre_delete.connect(remove_folder, sender=Folder)
