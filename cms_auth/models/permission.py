from django.db import models

from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType

from cms_auth.utils.validators import FOLDER_FILE_REGEX

from cms_auth.models.user import CMSUser
from cms_auth.constants import USER_ROLES
from filemanager.models import Folder

class Permission(models.Model):
    """
    Model for abstracting permissions based on user-roles 
    for different paths.
    """
    user = models.ForeignKey(
        CMSUser, on_delete=models.CASCADE, related_name="user_perms")
    role = models.CharField(max_length=3, choices=USER_ROLES)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, related_name="cms_permissions")
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey()

    def __str__(self):
        return f"{self.user} | {self.role}"

    class Meta:
        app_label = "cms_auth"
