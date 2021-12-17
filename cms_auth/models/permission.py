from django.db import models

from cms_auth.utils.validators import FOLDER_FILE_REGEX

from cms_auth.models.user import CMSUser
from cms_auth.constants import USER_ROLES


class Permission(models.Model):
    """
    Model for abstracting permissions based on user-roles 
    for different paths.
    """
    user = models.ForeignKey(
        CMSUser, on_delete=models.CASCADE, related_name="user_perms")
    path = models.CharField(max_length=1000, validators=[FOLDER_FILE_REGEX])
    role = models.CharField(max_length=3, choices=USER_ROLES)

    def __str__(self):
        return f"{self.user} | {self.path} | {self.role}"

    class Meta:
        app_label = "cms_auth"
