from django.db.models import Q
from django.contrib.contenttypes.models import ContentType
from rest_framework.permissions import IsAuthenticated

from chakra_auth.constants import NODE_MAINTAINER
from chakra_auth.models import Permission


class FooterPermission(IsAuthenticated):
    """
    Check permissions for Footer configuration.
    Only Node Maintainers of a folder can modify its footer config.
    """

    valid_roles = [NODE_MAINTAINER]

    def has_permission(self, request, view):
        """
        Check if user is authenticated for list/create operations
        """
        if not super().has_permission(request, view):
            return False
        
        user = request.user
        if user.is_chakra_admin:
            return True

        # For POST requests, check if user has permission on the folder
        if request.method == 'POST':
            folder_id = request.data.get('folder')
            if folder_id:
                ct = ContentType.objects.get(model='folder')
                return Permission.objects.filter(
                    Q(user=user) & 
                    Q(content_type=ct) & 
                    Q(object_id=folder_id) & 
                    Q(role=NODE_MAINTAINER)
                ).exists()
            return False

        return True

    def has_object_permission(self, request, view, obj):
        """
        Check if the user has access to the specific footer config
        """
        user = request.user
        if user.is_chakra_admin:
            return True

        ct = ContentType.objects.get(model='folder')
        
        if request.method in ['GET', 'PUT', 'PATCH', 'DELETE']:
            parent_folder = obj.folder
            # Walk up the folder hierarchy to check permissions
            folder = parent_folder
            while folder is not None:
                if Permission.objects.filter(
                    Q(user=user) & 
                    Q(content_type=ct) & 
                    Q(object_id=folder.id) & 
                    Q(role=NODE_MAINTAINER)
                ).exists():
                    return True
                folder = folder.parent

        return False
