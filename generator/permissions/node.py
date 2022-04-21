from pathlib import Path
from django.db.models import Q
from django.contrib.contenttypes.models import ContentType
from filemanager.models.folder import Folder
from rest_framework.permissions import IsAuthenticated
from chakra_auth.constants import NODE_MAINTAINER, PAGE_MAINTAINER
from chakra_auth.models import Permission


class HasNodePermission(IsAuthenticated):

    def has_object_permission(self, request, view, folder):
        """
          Checks if the user is the owner of the folder
        """

        user = request.user
        if user is None:
            return False
        if user.is_chakra_admin:
            return True
        ct = ContentType.objects.get(model='folder')
        while folder is not None:
            if Permission.objects.filter(
                    Q(user=user) & Q(content_type=ct) & Q(
                        object_id=folder.id) & Q(role=NODE_MAINTAINER)
                ).exists():
                    return True
            folder = folder.parent
        return False
