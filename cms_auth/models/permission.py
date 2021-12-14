from cms_auth.utils.constants import PATH_ROLES, FOLDER_REGEX
from django.db import models

from cms_auth.models.user import CMSUser


class Permission(models.Model):
    """
    Model for abstracting permissions based on user-roles for different paths.
    """
    user = models.ForeignKey(
        CMSUser, on_delete=models.CASCADE, related_name="user_perms")
    path = models.CharField(max_length=1000, validators=[FOLDER_REGEX])
    role = models.CharField(max_length=15, choices=PATH_ROLES)

    def __str__(self):
        return f"{self.path} {self.role}"

    class Meta:
        app_label = "cms_auth"
