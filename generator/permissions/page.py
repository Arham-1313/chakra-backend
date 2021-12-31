from pathlib import Path
from django.db.models import Q
from django.contrib.contenttypes.models import ContentType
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
            parent_node_pk = request.data.get('parent_node_pk', None)
            if parent_node_pk is None:
                return True
            ct = ContentType.objects.get(model='folder')
            if Permission.objects.filter(
                Q(user=user) & Q(content_type=ct) & Q(object_id=parent_node_pk) & Q(role=NODE_MAINTAINER)
            ).exists():
                return True
            else:
                return False

    def has_object_permission(self, request, view, obj):
        ct_folder = ContentType.objects.get(model='folder')
        ct_page = ContentType.objects.get(model='xmlpage')
        
        if request.method == "DELETE":
            if Permission.objects.filter(
                Q(user=request.user) & Q(content_type=ct_folder) & Q(object_id=obj.get_folder.pk) & Q(role=NODE_MAINTAINER)
            ).exists():
                return True
            else:
                return False
        elif request.method in ["PUT", "GET"]:
            if Permission.objects.filter(
                Q(user=request.user) & Q(role__in=self.valid_roles) & 
                ((Q(content_type=ct_folder) & Q(object_id=obj.get_folder.pk)) | (Q(content_type=ct_page) & Q(object_id=obj.pk)))
            ).exists():
                return True
            else:
                return False


class IsNodeOrPageMaintainer(IsAuthenticated):

    valid_roles = [NODE_MAINTAINER, PAGE_MAINTAINER]

    def has_permission(self, request, view):
        return super().has_permission(request, view)
    
    def has_object_permission(self, request, view, obj):
        
        ct_folder = ContentType.objects.get(model='folder')
        ct_page = ContentType.objects.get(model='xmlpage')
        
        if Permission.objects.filter(
                Q(user=request.user) & Q(role__in=self.valid_roles) & 
                ((Q(content_type=ct_folder) & Q(object_id=obj.get_folder.pk)) | (Q(content_type=ct_page) & Q(object_id=obj.pk)))
            ).exists():
                return True
        else:
            return False
