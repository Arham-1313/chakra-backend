from rest_framework.permissions import BasePermission
from cms_auth.constants import NODE_MAINTAINER, PAGE_MAINTAINER
from cms_auth.models import Permission
from django.db.models import Q

class PagePermission(BasePermission):
    """
    Check permissions for Pages
    """

    valid_roles = [NODE_MAINTAINER, PAGE_MAINTAINER]

    def has_permission(self, request, view):
        
        user = request.user
        path = request.data.get('path', None)
        if path is None:
            return False
        if Permission.objects.filter(
            Q(user=user) & Q(path=path) & Q(role_in=self.valid_roles)
        ).exists():
            return True
        
        return False
    
    def has_object_permission(self, request, view, obj):
        
        user = request.user
        path = obj.path
        if Permission.objects.filter(
            Q(user=user) & Q(path=path) & Q(role_in=self.valid_roles)
        ).exists():
            return True
        
        return False
