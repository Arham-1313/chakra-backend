import os
import re
import shutil
from django.http import HttpResponse
from django.conf import settings

from rest_framework import status, exceptions, viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.permissions import IsAuthenticated, AllowAny

from filemanager.serializers import FileSerializer
from filemanager.models import File, Folder, network_storage
from filemanager.utils.file import create_file
from filemanager.permissions.file import HasFileOwnerPermission
from filemanager.permissions.folder import HasFolderOwnerPermission

from cms_generator.settings import PERSONAL_ROOT, BASE_PROTECTED_URL

# Below method will be working in production version when nginx will serve.
# ToDo: Make the method work in django development mode also.


class FileAccessView(APIView):
    """
    This view allows authenticated users to view the files.

    The files can be viewed based on two conditions:
    1. The file belongs to the user
    2. The file is public
    """

    def get(self, request, format=None):
        path = request.path
        url = path.replace(BASE_PROTECTED_URL, '', 1)
        pk_chars = re.search(r'^\d+', url)
        pk = None
        if pk_chars:
            pk = int(pk_chars.group())
        person = request.user

        if File.objects.filter(relative_path=url).exists():
            file_object = File.objects.get(relative_path=url)
            response = HttpResponse(status=200)
            response['Content-Type'] = ''
            response['X-Accel-Redirect'] = '/external/{}'.format(url)
            return response
        if File.objects.filter(pk=pk).exists():
            file_object = File.objects.get(pk=pk)
            response = HttpResponse(status=200)
            response['Content-Type'] = ''
            response['X-Accel-Redirect'] = '/external/{}'.format(
                file_object.relative_path)
            return response

        response = HttpResponse(status=404)
        return response


class FileView(viewsets.ModelViewSet):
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
        'destroy': [HasFileOwnerPermission]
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

    def check_permission(self, permission, obj):
        if not permission.has_object_permission(permission, self.request, self, obj):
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
        folder_path = folder.get_path()
        file_name = file.file_name
        initial_destination_path = os.path.join(
            PERSONAL_ROOT, file.path)
        final_destination_path = os.path.join(PERSONAL_ROOT, folder_path,
                                              file_name)
        if not network_storage.exists(final_destination_path):
            shutil.copy(initial_destination_path, final_destination_path)
            create_file(folder, file_name)
            return Response(status=status.HTTP_200_OK)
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
            return Response(status=status.HTTP_200_OK)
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
            path = file.path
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
            if not os.path.exists(path):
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
