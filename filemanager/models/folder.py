import os
import uuid
import shutil


from django.db.models.signals import pre_delete
from django.db import models
from django.core.files.storage import FileSystemStorage
from django.conf import settings
from django.db.models import Model
from django.contrib.contenttypes.fields import GenericRelation

from cms_auth.models import CMSUser, Permission

class AbstractFolder(Model):
    """
    This abstract model holds basic properties of a folder
    """

    folder_name = models.CharField(
        max_length=255,
        blank=True,
    )

    # def save(self, *args, **kwargs):
    #     # if not self.folder_name:
    #     #     self.folder_name = self.person.user.username
    #     super().save(*args, **kwargs)

    def __str__(self):
        """
        Return the string representation of the model
        :return: the string representation of the model
        """

        return f'{self.folder_name}'

    class Meta:
        abstract = True


class Folder(AbstractFolder):
    """
    This Model holds information about a folder
    """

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

    def get_path(self):
        if self.parent == None:
            return self.folder_name
        return os.path.join(self.parent.path, self.folder_name)


def remove_folder(sender, instance, **kwargs):
    destination = instance.path
    try:
        path = os.path.join(
            settings.PERSONAL_ROOT,
            destination,
        )
        shutil.rmtree(path)
    except FileNotFoundError:
        pass
    except OSError:
        pass


pre_delete.connect(remove_folder, sender=Folder)
