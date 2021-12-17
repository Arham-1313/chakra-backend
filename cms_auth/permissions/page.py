from pathlib import Path
from django.db.models import Q
from rest_framework.permissions import IsAuthenticated
from cms_auth.constants import NODE_MAINTAINER, PAGE_MAINTAINER
from cms_auth.models import Permission
from cms_auth.constants import XML_ROOT_URL, HTML_ROOT_URL

class PagePermission(IsAuthenticated):
    """
    Check permissions for Pages
    """

    valid_roles = [NODE_MAINTAINER, PAGE_MAINTAINER]

    def has_permission(self, request, view):
        if request.method in ["POST", "GET"]:
            user = request.user
            node_path = request.data.get('node_path', None)
            
            if node_path is None: # Retrieve view
                return True
            
            node_path = HTML_ROOT_URL + node_path
            if request.method == "POST":
                if Permission.objects.filter(
                    Q(user=user) & Q(path=node_path) & Q(role=NODE_MAINTAINER)
                ).exists():
                    return True
                else:
                    return False
            else:
                if Permission.objects.filter(
                    Q(user=user) & Q(path=node_path) & Q(role__in=self.valid_roles)
                ).exists():
                    return True
                else:
                    return False
        
        elif request.method in ["DELETE", "PUT"]:
            return True

    def has_object_permission(self, request, view, obj):
        user = request.user
        page_path = obj.path
        node_path = str(Path(page_path).parent.as_posix())
        valid_paths = [page_path, node_path]
        if Permission.objects.filter(
            Q(user=user) & Q(path__in=valid_paths) & Q(role__in=self.valid_roles)
        ).exists():
            return True
        
        return False
