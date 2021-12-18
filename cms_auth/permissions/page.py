from pathlib import Path
from django.db.models import Q
from rest_framework.permissions import IsAuthenticated
from cms_auth.constants import NODE_MAINTAINER, PAGE_MAINTAINER
from cms_auth.models import Permission
from cms_auth.constants import XML_ROOT_URL, HTML_ROOT_URL


class XMLPagePermission(IsAuthenticated):
    """
    Check permissions for XML Pages
    """

    valid_roles = [NODE_MAINTAINER, PAGE_MAINTAINER]

    def has_permission(self, request, view):
        if request.method in ["PUT", "DELETE", "GET"]:
            return True
        elif request.method == "POST":
            user = request.user
            node_path = request.data.get('node_path', None)
            if node_path is None:
                return True
            node_path = f"{XML_ROOT_URL}{node_path}"
            if node_path is None:
                return False
            if Permission.objects.filter(
                Q(user=user) & Q(path=node_path) & Q(role=NODE_MAINTAINER)
            ).exists():
                return True
            else:
                return False

    def has_object_permission(self, request, view, obj):
        xml_path = obj.path
        node_path = str(Path(xml_path).parent.as_posix())
        valid_paths = [xml_path, node_path]
        if request.method == "DELETE":
            if Permission.objects.filter(
                Q(user=request.user) & Q(path=node_path) & Q(role=NODE_MAINTAINER)
            ).exists():
                return True
            else:
                return False
        elif request.method in ["PUT", "GET"]:
            if Permission.objects.filter(
                Q(user=request.user) & Q(path__in=valid_paths) & Q(role__in=self.valid_roles)
            ).exists():
                return True


class IsNodeOrPageMaintainer(IsAuthenticated):

    def has_permission(self, request, view):
        return super().has_permission(request, view)
    
    def has_object_permission(self, request, view, obj):
        xml_path = obj.path
        node_path = str(Path(xml_path).parent.as_posix())
        valid_paths = [xml_path, node_path]
        
        if Permission.objects.filter(
            Q(user=request.user) & Q(path__in=valid_paths) & Q(role__in=self.valid_roles)
        ).exists():
            return True
        else:
            return False
