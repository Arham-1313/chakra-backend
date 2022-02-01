import os
import shutil

from django.http import HttpResponse

from rest_framework.response import Response
from rest_framework import status, viewsets, exceptions
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework import mixins

from filemanager.serializers import FolderSerializer, SubFolderSerializer, RootFolderSerializer
from filemanager.models import Folder, network_storage
from filemanager.utils.file import create_file
from filemanager.utils.folder import create_folder
from filemanager.permissions.folder import HasFolderMoveCopyPermission, HasFolderOwnerPermission

from chakra_backend.settings import PERSONAL_ROOT
from chakra_auth.constants import JOSH_USER


class FolderViewSet(mixins.CreateModelMixin,
                    mixins.RetrieveModelMixin,
                    mixins.UpdateModelMixin,
                    mixins.DestroyModelMixin,
                    viewsets.GenericViewSet):
    """
    This view gets all the files in a folder corresponding
    to the logged in user
    """

    serializer_class = FolderSerializer
    permission_classes = [IsAuthenticated]
    permission_classes_by_action = {
        'default': [IsAuthenticated],
        'retrieve': [HasFolderOwnerPermission],
        'create': [HasFolderOwnerPermission],
        'get_root_folders': [IsAuthenticated],
        'get_parent_folders': [HasFolderOwnerPermission],
        'copy': [HasFolderOwnerPermission],
        'move': [HasFolderOwnerPermission],
        'rename': [HasFolderOwnerPermission],
    }

    def get_permissions(self):
        try:
            return [permission() for permission in self.permission_classes_by_action[self.action]]
        except KeyError as e:
            return [permission() for permission in self.permission_classes_by_action['default']]

    def get_queryset(self):
        queryset = Folder.objects.all()
        return queryset

    def check_permission(self, permission, *args):
        if not permission.has_object_permission(permission, self.request, self, *args):
            message = getattr(permission, 'message', None)
            code = getattr(permission, 'code', None)
            if self.request.authenticators and not self.request.successful_authenticator:
                raise exceptions.NotAuthenticated()
            raise exceptions.PermissionDenied(detail=message, code=code)

    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            parent = serializer.validated_data.get('parent')
        except Folder.DoesNotExist:
            return HttpResponse("Folder not found", status=status.http_400)
        self.check_object_permissions(request, parent)
        path = os.path.join(parent.get_path(),
                            serializer.validated_data.get('folder_name'))
        if network_storage.exists(path):
            return HttpResponse('A folder with same name already exists', status=status.HTTP_400_BAD_REQUEST)
        folder = Folder(**serializer.validated_data)
        folder.is_website_uploadable = parent.is_website_uploadable
        folder.save()
        res = SubFolderSerializer(folder)
        return Response(res.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'])
    def get_root_folders(self, request):
        person = self.request.user
        folders = Folder.objects.filter(
            permissions__user=person, permissions__role=JOSH_USER)
        serializer = RootFolderSerializer(
            folders, many=True
        )
        return Response(serializer.data)

    @action(methods=['get'], detail=True, url_name='parents', url_path='parents')
    def get_parent_folders(self, request, pk):
        try:
            folder = Folder.objects.get(pk=pk)
        except Folder.DoesNotExist:
            return HttpResponse('Folder Not available', status=status.HTTP_400_BAD_REQUEST)
        self.check_object_permissions(self.request, folder)
        user = request.user
        parents = []
        while folder != None:
            parents.insert(0, folder)
            if folder.permissions.filter(role=JOSH_USER, user=user).exists():
                break
            folder = folder.parent

        serializer = SubFolderSerializer(parents, many=True)
        return Response(serializer.data)

    @action(methods=['post'], detail=True, url_name='copy_folder', url_path='copy_folder')
    def copy(self, request, pk):
        data = request.data
        destination_id = int(data.get('destination', None))
        try:
            folder = Folder.objects.get(pk=pk)
        except Folder.DoesNotExist:
            return HttpResponse('Folder doesnot found', status=status.HTTP_400_BAD_REQUEST)
        self.check_object_permissions(self.request, folder)
        try:
            destination = Folder.objects.get(pk=destination_id)
        except Folder.DoesNotExist:
            return HttpResponse('destination folder doesnot found', status=status.HTTP_400_BAD_REQUEST)
        self.check_object_permissions(request, destination)
        self.check_permission(HasFolderMoveCopyPermission, folder, destination)
        folder_path = folder.get_path()
        folder_name = folder.folder_name
        initial_destination_path = os.path.join(
            PERSONAL_ROOT, folder_path)
        final_destination_path = os.path.join(PERSONAL_ROOT, destination.get_path(),
                                              folder_name)
        if not network_storage.exists(final_destination_path):
            new_folder = create_folder(destination, folder_name)
            self.create_folders_recursively(
                new_folder, initial_destination_path)
            if os.path.exists(final_destination_path):
                shutil.rmtree(final_destination_path)
            shutil.copytree(initial_destination_path, final_destination_path)
            serializer = self.get_serializer(new_folder)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return HttpResponse('Folder with same name already exists', status=status.HTTP_400_BAD_REQUEST)

    def create_folders_recursively(self, parent_folder, source_folder_path):
        folder_batch = []
        for (dirpath, dirnames, filenames) in os.walk(source_folder_path):
            for filename in filenames:
                create_file(parent_folder, filename)
            for foldername in dirnames:
                new_folder = create_folder(parent_folder, foldername)
                folder_batch.append(new_folder)
            break

        for folder in folder_batch:
            self.create_folders_recursively(folder, str(
                os.path.join(source_folder_path, folder.folder_name)))

    @action(methods=['post'], detail=True, url_name='move_folder', url_path='move_folder')
    def move(self, request, pk):
        data = request.data
        destination_id = int(data.get('destination', None))
        try:
            folder = Folder.objects.get(pk=pk)
        except Folder.DoesNotExist:
            return HttpResponse('folder doesnot found', status=status.HTTP_400_BAD_REQUEST)
        self.check_object_permissions(self.request, folder)
        try:
            destination = Folder.objects.get(pk=destination_id)
        except Folder.DoesNotExist:
            return HttpResponse('destination folder doesnot found', status=status.HTTP_400_BAD_REQUEST)
        self.check_object_permissions(request, destination)
        self.check_permission(HasFolderMoveCopyPermission, folder, destination)
        folder_name = folder.folder_name
        initial_destination_path = os.path.join(
            PERSONAL_ROOT, folder.get_path())
        final_destination_path = os.path.join(PERSONAL_ROOT,
                                              destination.get_path(),
                                              folder_name)
        if not os.path.exists(final_destination_path):
            os.rename(initial_destination_path, final_destination_path)
            folder.parent = destination
            folder.save(overide=True)
            serializer = self.get_serializer(folder)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return HttpResponse('Folder with same name already exists', status=status.HTTP_400_BAD_REQUEST)

    @action(methods=['post'], detail=True, url_name='rename_folder', url_path='rename_folder')
    def rename(self, request, pk):
        data = dict(request.data)
        new_name = data.get('new_name', None)
        if new_name:
            new_name = new_name[0]
        folder = Folder.objects.get(pk=pk)
        self.check_object_permissions(self.request, folder)
        old_name = folder.folder_name

        if old_name and new_name and old_name != new_name:
            folder_path = str(folder.get_path())
            if folder.parent:
                parent_folder_path = folder.parent.get_path()
            else:
                parent_folder_path = ""
            updated_foldername = new_name

            initial_destination = os.path.join(
                PERSONAL_ROOT,
                folder_path
            )
            final_destination = os.path.join(
                PERSONAL_ROOT,
                parent_folder_path,
                updated_foldername,
            )
            if not os.path.exists(final_destination):
                os.rename(initial_destination, final_destination)
                folder.folder_name = new_name
                folder.save(overide=True)
                serializer = self.get_serializer(folder)
                return Response(serializer.data, status=status.HTTP_200_OK)
            else:
                return HttpResponse('Folder with same name already exists', status=status.HTTP_400_BAD_REQUEST)
        else:
            return HttpResponse('New name should be different than old name', status=status.HTTP_400_BAD_REQUEST)
