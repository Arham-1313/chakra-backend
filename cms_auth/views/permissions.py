from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.contenttypes.models import ContentType
from filemanager.models import Folder
from generator.models import XMLPage
from generator.serializers import XMLPageSerializer
from generator.utils.validnodes_config import VALID_CHILDREN
from filemanager.serializers import RootFolderSerializer
from cms_auth.models import CMSUser, Permission
from cms_auth.constants import JOSH_USER, NODE_MAINTAINER, PAGE_MAINTAINER
from generator.constants import JSOH_USER_FOLDER, XML_FOLDER
from cms_auth.permissions import IsCMSAdmin
from cms_auth.serializers import PermissionSerializer


class UserPermissionsViewset(viewsets.ViewSet):
    """
    Class Viewsey to handle permissions related
    to node, page maintainer and josh users
    """

    permission_classes = (IsCMSAdmin,)

    def list(self, request):
        """
        List the permissions objects
        
        params = {
            "role": "nod"|"jos"|"pag",
            "pk": Could be of Folder or XMLPage,
        }
        """

        role = request.query_params.get('role', '')
        pk = request.query_params.get('pk', None)
        if role not in [NODE_MAINTAINER, JOSH_USER, PAGE_MAINTAINER]:
            return Response({"error": "Invalid role"}, status=status.HTTP_400_BAD_REQUEST)
        if pk is None:
            return Response({"error": "Invalid pk"}, status=status.HTTP_400_BAD_REQUEST)
        
        if role == PAGE_MAINTAINER:
            ct_page = ContentType.objects.get_for_model(XMLPage)
            permissions = Permission.objects.filter(
                content_type=ct_page,
                object_id=pk,
                role=PAGE_MAINTAINER,
            )
            # Also send Node maintainers permissions for that page
            try:
                xml_page_obj = XMLPage.objects.get(pk=pk)
            except XMLPage.DoesNotExist:
                return Response({"msg": f"XMLPage with id {pk} does not exist"}, status=status.HTTP_404_NOT_FOUND)
            permissions = permissions.union(xml_page_obj.get_node_maintainers_permissions)

        else:
            # For Josh Users and Node Maintainers
            ct = ContentType.objects.get_for_model(Folder)
            try:
                folder_obj = Folder.objects.get(pk=pk)
            except Folder.DoesNotExist:
                return Response({"msg": f"Folder with id {pk} does not exist"}, status=status.HTTP_404_NOT_FOUND)
            
            permissions = Permission.objects.none()

            while folder_obj.parent.parent is not None:
                permissions |= Permission.objects.filter(
                    content_type=ct,
                    object_id=folder_obj.pk,
                    role=role,
                )
                folder_obj = folder_obj.parent
            
            permissions |= Permission.objects.filter(
                content_type=ct, object_id=folder_obj.pk, role=role)
        
        serializer = PermissionSerializer(permissions, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


    def create(self, request):
        """
        Create new user permission

        data = {
            "users_pk": [],
            "role": "nod"|"jos"|"pag",
            "pk": [Could be of Folder or XMLPage],
        }
        """
        
        users_pk = request.data.get('users_pk', [])
        role = request.data.get('role', '')
        pk = request.data.get('pk', [])
        if role not in [NODE_MAINTAINER, JOSH_USER, PAGE_MAINTAINER]:
            return Response({"error": "Invalid role"}, status=status.HTTP_400_BAD_REQUEST)
        if not pk:
            return Response({"error": "Empty pk"}, status=status.HTTP_400_BAD_REQUEST)
        cms_users = []
        for _pk in users_pk:
            try:
                cms_user_obj = CMSUser.objects.get(pk=_pk)
            except CMSUser.DoesNotExist:
                return Response({"msg": f"CMSUser with id {_pk} does not exist"}, status=status.HTTP_404_NOT_FOUND)
            cms_users.append(cms_user_obj)

        if role == PAGE_MAINTAINER:
            for page_pk in pk:
                try:
                    xml_page_obj = XMLPage.objects.get(pk=page_pk)
                except XMLPage.DoesNotExist:
                    return Response({"msg": f"XMLPage with id {pk} does not exist"}, status=status.HTTP_404_NOT_FOUND)
            ct = ContentType.objects.get_for_model(XMLPage)
            for page_pk in pk:
                for cms_user in cms_users:
                    Permission.objects.get_or_create(
                        user=cms_user,
                        content_type=ct,
                        object_id=page_pk,
                        role=PAGE_MAINTAINER
                    )

        else:
            # For Josh Users and Node Maintainers
            
            for folder_pk in pk: 
                try:
                    folder_obj = Folder.objects.get(pk=folder_pk)
                except Folder.DoesNotExist:
                    return Response({"msg": f"Folder with id {pk} does not exist"}, status=status.HTTP_404_NOT_FOUND)
            
            ct = ContentType.objects.get_for_model(Folder)
            permission_objs = []
            
            for folder_pk in pk:
                for cms_user in cms_users:
                    Permission.objects.get_or_create(
                        user=cms_user,
                        content_type=ct,
                        object_id=folder_pk,
                        role=role
                    )
            
        return Response({"msg": "Permissions created successfully"}, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['post'])
    def delete(self, request):
        """
        Delete user permissions

        data = {
            "users_pk": [],
            "role": "nod"|"jos"|"pag",
            "pk": [Could be of Folder or XMLPage],
        }
        """
        
        users_pk = request.data.get('users_pk', [])
        role = request.data.get('role', '')
        pk = request.data.get('pk', [])
        if role not in [NODE_MAINTAINER, JOSH_USER, PAGE_MAINTAINER]:
            return Response({"error": "Invalid role"}, status=status.HTTP_400_BAD_REQUEST)
        if not pk:
            return Response({"error": "Empty pk"}, status=status.HTTP_400_BAD_REQUEST)

        if role == PAGE_MAINTAINER:
            ct = ContentType.objects.get_for_model(XMLPage)
            permission_objs = Permission.objects.filter(
                user__pk__in=users_pk,
                content_type=ct,
                object_id__in=pk,
                role=role,
            )
            permission_objs.delete()
        else:
            # For Josh Users and Node Maintainers
            ct = ContentType.objects.get_for_model(Folder)
            permission_objs = Permission.objects.filter(
                user__pk__in=users_pk,
                content_type=ct,
                object_id__in=pk,
                role=role,
            )
            permission_objs.delete()

        return Response({"msg": "Permissions deleted successfully"}, status=status.HTTP_200_OK)
        
    @action(methods=["get"], detail=False)
    def get_pages(self, request):
        """
        Returns the list of pages from
        given parent node

        params = {
            "parent_node_pk": pk of parent node,
        }
        """

        parent_node_pk = request.query_params.get('parent_node_pk', None)
        if parent_node_pk is None:
            return Response({
                "msg": "parent_node_pk is required"
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            parent_node = Folder.objects.get(pk=parent_node_pk)
        except Folder.DoesNotExist:
            return Response({"msg": "Parent node does not exist"}, status=status.HTTP_404_NOT_FOUND)
        
        files = parent_node.files.all()
        pages = []
        for file in files:
            if getattr(file, "draft_xml_page", None):
                pages.append(file.draft_xml_page)
            elif getattr(file, "xml_page", None):
                pages.append(file.xml_page)

        serializer = XMLPageSerializer(pages, many=True)
        
        return Response(serializer.data)
    
    @action(methods=["get"], detail=False)
    def get_nodes(self, request):
        """
        Returns the list of nodes from
        given special node

        params = {
            "parent_node_pk": pk of special node,
        }
        """

        parent_node_pk = request.query_params.get('parent_node_pk', None)
        if parent_node_pk is None:
            return Response({
                "msg": "parent_node_pk is required"
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            parent_node = Folder.objects.get(pk=parent_node_pk)
        except Folder.DoesNotExist:
            return Response({"msg": "Parent node does not exist"}, status=status.HTTP_404_NOT_FOUND)
        
        nodes = Folder.objects.filter(parent=parent_node)
        serializer = RootFolderSerializer(nodes, many=True)
        
        return Response(serializer.data)
    
    @action(methods=["get"], detail=False)
    def get_josh_folders(self, request):
        """
        Returns the list of josh folders
        """
        
        parent = Folder.objects.get(folder_name=JSOH_USER_FOLDER)
        nodes = parent.folders.all()
        serializer = RootFolderSerializer(nodes, many=True)
        
        return Response(serializer.data)

    @action(methods=["get"], detail=False)
    def get_special_nodes(self, request):
        """
        Returns the list of special nodes
        """
        
        special_nodes = Folder.objects.filter(folder_name__in=VALID_CHILDREN.keys(), parent__folder_name=XML_FOLDER)
        serializer = RootFolderSerializer(special_nodes, many=True)
        
        return Response(serializer.data)
