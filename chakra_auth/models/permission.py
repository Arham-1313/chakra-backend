from django.db import models

from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType

from chakra_auth.utils.validators import FOLDER_FILE_REGEX

from chakra_auth.models.user import ChakraUser
from chakra_auth.constants import USER_ROLES


class Permission(models.Model):
    """
    Model for abstracting permissions based on user-roles 
    for different paths.
    """
    user = models.ForeignKey(
        ChakraUser, on_delete=models.CASCADE, related_name="user_perms")
    role = models.CharField(max_length=3, choices=USER_ROLES)
    content_type = models.ForeignKey(
        ContentType, on_delete=models.CASCADE, related_name="chakra_permissions", null=True)
    object_id = models.PositiveIntegerField(null=True)
    content_object = GenericForeignKey()

    def __str__(self):

        ref_obj = self.content_object
        ref_prop = f"{ref_obj}"
        model_class = ref_obj.__class__.__name__
        if model_class in ['File', 'Folder']:

            if model_class == 'File':
                ref_prop = f"{ref_obj.id} {ref_obj.file_name}"
            else:
                ref_prop = f"{ref_obj.id} {ref_obj.folder_name}"
        return f"{self.user}:{self.role} -- {model_class}: {ref_prop}"

    class Meta:
        app_label = "chakra_auth"
