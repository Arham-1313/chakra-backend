import os
import shutil

from django.conf import settings
from django.contrib.contenttypes.fields import GenericRelation
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Model
from django.db.models.signals import post_delete, post_save, pre_delete
from django.utils.translation import gettext_lazy as _

from chakra_auth.models import Permission
from chakra_backend.settings import PERSONAL_ROOT
from confman.models import Shorturl
from confman.signals.josh_folder_update import create_josh_config


class Folder(Model):
    """
    This model holds basic properties of a folder
    """

    folder_name = models.CharField(
        max_length=255,
    )
    parent = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        related_name='folders',
        on_delete=models.CASCADE,
    )

    is_website_uploadable = models.BooleanField(default=True)

    permissions = GenericRelation(Permission, related_query_name='folders')
    josh_shorturls = GenericRelation(Shorturl, related_query_name='josh_folders')

    class Meta:
        app_label = 'filemanager'

    def __str__(self):
        """
        Return the string representation of the model
        :return: the string representation of the model
        """

        return f'{self.id}: {self.folder_name}--{self.relative_path}'

    def get_path(self):
        if self.parent is None:
            return self.folder_name
        return os.path.join(self.parent.get_path(), self.folder_name)

    @property
    def relative_path(self):
        return os.path.join(self.get_path())

    @property
    def path(self):
        return os.path.join(settings.PERSONAL_ROOT, self.get_path())

    @property
    def maintainers(self):
        folder = self
        ct_folder = ContentType.objects.get_for_model(Folder)
        maintainers = Permission.objects.none()
        while folder.parent.parent is not None:
            maintainers |= Permission.objects.filter(content_type=ct_folder, object_id=folder.pk)
            folder = folder.parent
        maintainers |= Permission.objects.filter(content_type=ct_folder, object_id=folder.pk)

        return maintainers.distinct()

    @property
    def descendents(self):
        descendents = self.folders.all()
        for folder in self.folders.all():
            descendents |= folder.descendents
        return descendents

    def clean(self):
        path = os.path.join(settings.PERSONAL_ROOT, self.get_path())
        if os.path.exists(path):
            raise ValidationError(_('folder with same name already exists'))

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


def make_empty_folder(sender, instance, **kwargs):
    created = kwargs.get('created', True)
    if created:
        path = os.path.join(settings.PERSONAL_ROOT, instance.get_path())
        os.makedirs(path, exist_ok=True)


def update_children_paths(sender, instance, **kwargs):
    created = kwargs.get('created', True)
    # post_save always passes update_fields, as None when the save did not name any.
    updated_fields = kwargs.get('update_fields') or ()
    if not created and 'folder_name' in updated_fields:
        folders = []
        folders.append(instance)
        while len(folders) > 0:
            curr_folder = folders.pop()
            for folder in curr_folder.folders.all():
                folders.append(folder)
            for file in curr_folder.files.all():
                file.upload.name = file.relative_path
                file.save(overide=True)


pre_delete.connect(remove_folder, sender=Folder)
post_save.connect(make_empty_folder, sender=Folder)
post_save.connect(update_children_paths, sender=Folder)
post_save.connect(create_josh_config, sender=Folder)
post_delete.connect(create_josh_config, sender=Folder)
