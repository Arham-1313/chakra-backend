from pathlib import Path
from django.db.models import Q
from django.contrib.contenttypes.models import ContentType
from filemanager.models.folder import Folder
from rest_framework.permissions import IsAuthenticated
from chakra_auth.constants import NODE_MAINTAINER, PAGE_MAINTAINER
from chakra_auth.models import Permission
from chakra_auth.constants import PAGE_MAINTAINER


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
        if user.id in folder.maintainers.values_list('user', flat=True):
            return True
        page_permissions = Permission.objects.filter(
            role=PAGE_MAINTAINER, user=user)
        for permission in page_permissions:
            page = permission.xml_pages.get()
            if page.get_folder == folder:
                return True
        return False
