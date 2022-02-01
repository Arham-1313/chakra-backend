import os
import shutil
import mimetypes

from django.http import HttpResponse

from rest_framework import status, exceptions, viewsets
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.permissions import IsAuthenticated
from rest_framework import mixins

from filemanager.serializers import FileSerializer
from filemanager.models import File, Folder, network_storage
from filemanager.utils.file import create_file
from filemanager.permissions.file import HasFileOwnerPermission, HasFileUploadPermission
from filemanager.permissions.folder import HasFolderOwnerPermission

from chakra_backend.settings import PERSONAL_ROOT, BASE_PROTECTED_URL
from chakra_auth.constants import JOSH_USER

# TODO: remove list view from model viewset


class FileView(mixins.CreateModelMixin,
               mixins.RetrieveModelMixin,
               mixins.UpdateModelMixin,
               mixins.DestroyModelMixin,
               viewsets.GenericViewSet):
    """
    This view allows a user to upload, edit and delete a file
    """
    serializer_class = FileSerializer
    parser_classes = (FormParser, MultiPartParser, JSONParser)

    permission_classes_by_action = {
        'default': [IsAuthenticated],
        'retrieve': [HasFileOwnerPermission],
        'create': [HasFolderOwnerPermission],
        'copy': [HasFileOwnerPermission],
        'move': [HasFileOwnerPermission],
        'rename': [HasFileOwnerPermission],
        'destroy': [HasFileOwnerPermission],
        'download': [HasFileOwnerPermission],
        'get_root_files': [IsAuthenticated],
    }

    def get_permissions(self):
        try:
            return [permission() for permission in self.permission_classes_by_action[self.action]]
        except KeyError as e:
            return [permission() for permission in self.permission_classes_by_action['default']]

    def get_queryset(self):
        queryset = File.objects.all()
        return queryset

    def create(self, request, *args, **kwargs):
        data = request.data
        try:
            folder = Folder.objects.get(pk=int(data.get('folder')))
            parent_folder = folder
        except Folder.DoesNotExist:
            return HttpResponse('parent folder doesnot found', status=status.HTTP_400_BAD_REQUEST)
        self.check_object_permissions(self.request, parent_folder)
        self.check_permission(HasFileUploadPermission, data, parent_folder)
        file_name = data.get('file_name')
        path = os.path.join(parent_folder.get_path(), file_name)
        if not network_storage.exists(path):
            new_file = File.objects.create(upload=data.get('upload'),
                                           file_name=file_name,
                                           folder=parent_folder,
                                           )
            serializer = self.get_serializer(new_file)
            headers = self.get_success_headers(serializer.data)
            return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
        else:
            return HttpResponse("a file with same name already exists", status=status.HTTP_400_BAD_REQUEST)

    def check_permission(self, permission, *args):
        if not permission.has_object_permission(permission, self.request, self, *args):
            message = getattr(permission, 'message', None)
            code = getattr(permission, 'code', None)
            if self.request.authenticators and not self.request.successful_authenticator:
                raise exceptions.NotAuthenticated()
            raise exceptions.PermissionDenied(detail=message, code=code)

    @action(methods=['post'], detail=True, url_name='copy_file', url_path='copy_file')
    def copy(self, request, pk):
        data = request.data
        destination = int(data.get('destination', None))
        try:
            file = File.objects.get(pk=pk)
        except File.DoesNotExist:
            return HttpResponse('file doesnot found', status=status.HTTP_400_BAD_REQUEST)
        self.check_object_permissions(self.request, file)
        try:
            folder = Folder.objects.get(pk=destination)
        except Folder.DoesNotExist:
            return HttpResponse('destination folder doesnot found', status=status.HTTP_400_BAD_REQUEST)
        self.check_permission(HasFolderOwnerPermission, folder)
        self.check_permission(HasFileUploadPermission, file, folder)
        folder_path = folder.get_path()
        file_name = file.file_name
        initial_destination_path = os.path.join(
            PERSONAL_ROOT, file.path)
        final_destination_path = os.path.join(PERSONAL_ROOT, folder_path,
                                              file_name)
        if not network_storage.exists(final_destination_path):
            shutil.copy(initial_destination_path, final_destination_path)
            new_file = create_file(folder, file_name)
            serializer = self.get_serializer(new_file)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return HttpResponse("a file with same name already exists", status=status.HTTP_400_BAD_REQUEST)

    @action(methods=['post'], detail=True, url_name='move_file', url_path='move_file')
    def move(self, request, pk):
        data = request.data
        destination_id = int(data.get('destination', None))
        try:
            file = File.objects.get(pk=pk)
        except File.DoesNotExist:
            return HttpResponse('file doesnot found', status=status.HTTP_400_BAD_REQUEST)
        self.check_object_permissions(request, file)
        try:
            destination = Folder.objects.get(pk=destination_id)
        except Folder.DoesNotExist:
            return HttpResponse('destination folder doesnot found', status=status.HTTP_400_BAD_REQUEST)
        self.check_permission(HasFileUploadPermission, file, destination)
        self.check_permission(HasFolderOwnerPermission, destination)
        folder_path = destination.get_path()
        file_name = file.file_name
        initial_destination_path = file.path
        final_destination_path = os.path.join(PERSONAL_ROOT,
                                              folder_path,
                                              file_name)
        upload_name = os.path.join(folder_path, file_name)
        if not os.path.exists(final_destination_path):
            os.rename(initial_destination_path, final_destination_path)
            file.folder = destination
            file.upload.name = str(upload_name)
            file.save(overide=True)
            serializer = self.get_serializer(file)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return HttpResponse("a file with same name already exists", status=status.HTTP_400_BAD_REQUEST)

    @action(methods=['post'], detail=True, url_name='rename_file', url_path='rename_file')
    def rename(self, request, pk):
        data = dict(request.data)
        new_name = data.get('new_name', None)
        if new_name:
            new_name = new_name[0]
        try:
            file = File.objects.get(pk=pk)
        except File.DoesNotExist:
            return HttpResponse("File doesnot found", status=status.HTTP_400_BAD_REQUEST)
        self.check_object_permissions(request, file)
        old_name = file.file_name
        if old_name and new_name and old_name != new_name:
            folder_path = str(file.folder.get_path())
            updated_filename = new_name
            initial_destination = file.path
            final_destination = os.path.join(
                PERSONAL_ROOT,
                folder_path,
                updated_filename,
            )
            upload_name = os.path.join(
                folder_path,
                updated_filename
            )
            if not os.path.exists(final_destination):
                os.rename(initial_destination, final_destination)
                file.upload.name = str(upload_name)
                file.file_name = new_name
                file.save(overide=True)
                serializer = self.get_serializer(file)
                return Response(serializer.data, status=status.HTTP_200_OK)
            else:
                return HttpResponse("a file with same name already exists", status=status.HTTP_400_BAD_REQUEST)
        else:
            return HttpResponse("No Change in file name!", status=status.HTTP_400_BAD_REQUEST)

    @action(methods=['get'], detail=True, url_name='download', url_path='download')
    def download(self, request, pk):
        try:
            file = File.objects.get(pk=pk)
        except File.DoesNotExist:
            return HttpResponse("file not found", status=status.HTTP_400_BAD_REQUEST)
        self.check_object_permissions(request, file)
        filepath = file.path
        path = open(filepath, 'rb')
        mime_type, _ = mimetypes.guess_type(filepath)
        response = HttpResponse(path, content_type=mime_type)
        response['Content-Disposition'] = "attachment; filename=%s" % file.file_name
        return response

    @action(methods=['get'], detail=False, url_name='get_root_files', url_path='get_root_files')
    def get_root_files(self, request):
        person = self.request.user
        files = File.objects.filter(
            permissions__user=person, permissions__role=JOSH_USER)
        serializer = self.get_serializer(
            files, many=True
        )
        return Response(serializer.data, status=status.HTTP_200_OK)
