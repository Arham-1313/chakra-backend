from pathlib import Path
from django.db.models import Q
from django.contrib.contenttypes.models import ContentType
from rest_framework.permissions import IsAuthenticated
from chakra_auth.constants import NODE_MAINTAINER
from chakra_auth.models import Permission


class MenuPermission(IsAuthenticated):
    """
    Check permissions for Menus
    """

    valid_roles = [NODE_MAINTAINER]

    def has_object_permission(self, request, view, obj):
        """
        Check if the person has access to that 
        """

        user = request.user
        if user.is_chakra_admin is True:
            return True
        ct = ContentType.objects.get(model='folder')
        if request.method in ['PUT','GET']:
            parent_folder = obj.folder
            if Permission.objects.filter(Q(user=user) & Q(content_type=ct) & Q(object_id=parent_folder.id) & Q(role=NODE_MAINTAINER)).exists():
                return True
        
        return False
