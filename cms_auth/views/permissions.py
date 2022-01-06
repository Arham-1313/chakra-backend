from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.contenttypes.models import ContentType
from filemanager.models import Folder
from generator.models import XMLPage
from generator.serializers import XMLPageSerializer
from filemanager.serializers import RootFolderSerializer
from cms_auth.models import CMSUser, Permission
from cms_auth.constants import JOSH_USER, NODE_MAINTAINER, PAGE_MAINTAINER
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
            "role": "nod",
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
            ct = ContentType.objects.get_for_model(XMLPage)
            permissions = Permission.objects.filter(
                content_type=ct,
                object_id=pk,
                role=PAGE_MAINTAINER,
            )
        else:
            # For Josh Users and Node Maintainers
            ct = ContentType.objects.get_for_model(Folder)
            permissions = Permission.objects.filter(
                content_type=ct,
                object_id=pk,
                role=role,
            )
        
        serializer = PermissionSerializer(permissions, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


    def create(self, request):
        """
        Create new user permission

        data = {
            "users_pk": [],
            "role": "nod"
            "pk": Could be of Folder or XMLPage,
        }
        """
        
        users_pk = request.data.get('users_pk', [])
        role = request.data.get('role', '')
        pk = request.data.get('pk', None)
        if role not in [NODE_MAINTAINER, JOSH_USER, PAGE_MAINTAINER]:
            return Response({"error": "Invalid role"}, status=status.HTTP_400_BAD_REQUEST)
        if pk is None:
            return Response({"error": "Invalid pk"}, status=status.HTTP_400_BAD_REQUEST)
        cms_users = []
        for _pk in users_pk:
            try:
                cms_user_obj = CMSUser.objects.get(pk=_pk)
            except CMSUser.DoesNotExist:
                return Response({"msg": f"CMSUser with id {_pk} does not exist"}, status=status.HTTP_404_NOT_FOUND)
            cms_users.append(cms_user_obj)

        if role == PAGE_MAINTAINER:
            try:
                xml_page_obj = XMLPage.objects.get(pk=pk)
            except XMLPage.DoesNotExist:
                return Response({"msg": f"XMLPage with id {pk} does not exist"}, status=status.HTTP_404_NOT_FOUND)
            ct = ContentType.objects.get_for_model(XMLPage)
            for cms_user in cms_users:
                Permission.objects.get_or_create(
                    user=cms_user,
                    content_type=ct,
                    object_id=pk,
                    role=PAGE_MAINTAINER
                )
        else:
            # For Josh Users and Node Maintainers
            try:
                folder_obj = Folder.objects.get(pk=pk)
            except Folder.DoesNotExist:
                return Response({"msg": f"Folder with id {pk} does not exist"}, status=status.HTTP_404_NOT_FOUND)
            ct = ContentType.objects.get_for_model(Folder)
            for cms_user in cms_users:
                Permission.objects.get_or_create(
                    user=cms_user,
                    content_type=ct,
                    object_id=pk,
                    role=role
                )
            
        return Response({"msg": "Permissions created successfully"}, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['post'])
    def delete(self, request):
        """
        Delete user permissions

        data = {
            "users_pk": [],
            "role": "nod"
            "pk": Could be of Folder or XMLPage,
            "content_type": "xmlpage" or "folder"
        }
        """
        
        users_pk = request.data.get('users_pk', [])
        role = request.data.get('role', '')
        pk = request.data.get('pk', None)
        content_type = request.data.get('content_type', '')
        if role not in [NODE_MAINTAINER, JOSH_USER, PAGE_MAINTAINER]:
            return Response({"error": "Invalid role"}, status=status.HTTP_400_BAD_REQUEST)
        if pk is None:
            return Response({"error": "Invalid pk"}, status=status.HTTP_400_BAD_REQUEST)
        if content_type not in ['xmlpage', 'folder']:
            return Response({"error": "Invalid content_type"}, status=status.HTTP_400_BAD_REQUEST)

        ct = ContentType.objects.get(model=content_type)
        permission_objs = Permission.objects.filter(
            user__pk__in=users_pk,
            role=role,
            content_type=ct,
            object_id=pk
        )
        permission_objs.delete()

        return Response({"msg": "Permissions deleted successfully"}, status=status.HTTP_200_OK)
        
    @action(methods=["get"], detail=False, permission_classes=[IsAuthenticated])
    def get_pages(self, request):
        """
        Returns the list of pages from
        given parent node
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
        
        pages = [page for page in  XMLPage.objects.all() if page.get_folder == parent_node]
        serializer = XMLPageSerializer(pages, many=True)
        
        return Response(serializer.data)
    
    @action(methods=["get"], detail=False, permission_classes=[IsAuthenticated])
    def get_nodes(self, request):
        """
        Returns the list of nodes from
        given parent node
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
    
    @action(methods=["get"], detail=False, permission_classes=[IsAuthenticated])
    def get_josh_folders(self, request):
        """
        Returns the list of josh folders
        """
        
        parent = Folder.objects.get(folder_name="JoshUsers")
        nodes = parent.folders.all()
        serializer = RootFolderSerializer(nodes, many=True)
        
        return Response(serializer.data)
