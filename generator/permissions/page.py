from pathlib import Path
from django.db.models import Q
from django.contrib.contenttypes.models import ContentType
from filemanager.models.folder import Folder
from rest_framework.permissions import IsAuthenticated
from chakra_auth.constants import NODE_MAINTAINER, PAGE_MAINTAINER
from chakra_auth.models import Permission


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
            if user.is_chakra_admin is True:
                return True
            parent_node_pk = request.data.get('parent_node_pk', None)
            if parent_node_pk is None:
                return True
            ct = ContentType.objects.get(model='folder')
            try:
                folder = Folder.objects.get(pk=parent_node_pk)
            except Folder.DoesNotExist:
                return False

            while folder.parent.parent is not None:
                if Permission.objects.filter(
                    Q(user=user) & Q(content_type=ct) & Q(
                        object_id=folder.id) & Q(role=NODE_MAINTAINER)
                ).exists():
                    return True
                folder = folder.parent
            if Permission.objects.filter(
                Q(user=user) & Q(content_type=ct) & Q(
                    object_id=folder.id) & Q(role=NODE_MAINTAINER)
            ).exists():
                return True
            else:
                return False

    def has_object_permission(self, request, view, obj):
        if request.user.is_chakra_admin is True:
            return True
        ct_page = ContentType.objects.get(
            app_label='generator', model='xmlpage')
        if request.method == "DELETE":
            return obj.get_node_maintainers_permissions.filter(user=request.user).exists()

        elif request.method in ["PUT", "GET"]:
            node_maintainer = obj.get_node_maintainers_permissions.filter(
                user=request.user).exists()
            page_maintainer = Permission.objects.filter(
                Q(user=request.user) & Q(role=PAGE_MAINTAINER) & (Q(content_type=ct_page) & Q(object_id=obj.pk))).exists()
            return node_maintainer | page_maintainer


class IsNodeOrPageMaintainer(IsAuthenticated):

    valid_roles = [NODE_MAINTAINER, PAGE_MAINTAINER]

    def has_permission(self, request, view):
        if request.user.is_authenticated and request.user.is_chakra_admin:
            return True
        return super().has_permission(request, view)

    def has_object_permission(self, request, view, obj):
        if request.user.is_chakra_admin:
            return True
        ct_folder = ContentType.objects.get(model='folder')
        ct_page = ContentType.objects.get(
            app_label='generator', model='xmlpage')

        node_maintainer = obj.get_node_maintainers_permissions.filter(
            user=request.user).exists()
        page_maintainer = Permission.objects.filter(
            Q(user=request.user) & Q(role=PAGE_MAINTAINER) & (Q(content_type=ct_page) & Q(object_id=obj.pk))).exists()
        return node_maintainer | page_maintainer


class IsNodeMaintainer(IsAuthenticated):
    """
    Check permission for a Node
    """

    def has_object_permission(self, request, view, obj):
        if request.user.is_chakra_admin:
            return True
        if request.user.pk in obj.maintainers.values_list('user', flat=True):
            return True
        return False
