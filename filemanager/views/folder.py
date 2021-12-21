from django.http import HttpResponse

from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated

from filemanager.serializers import FolderSerializer, SubFolderSerializer, RootFolderSerializer
from filemanager.models import Folder

class FolderViewSet(viewsets.ModelViewSet):
    """
    This view gets all the files in a folder corresponding
    to the logged in user
    """

    serializer_class = FolderSerializer
    permission_classes = [IsAuthenticated]
    permission_classes_by_action = {
        # 'destroy': [HasFolderOwnerPermission],
        'default': [IsAuthenticated],
        # 'get_parent_folders': [HasParentPermission]
    }

    def get_permissions(self):
        try:
            return [permission() for permission in self.permission_classes_by_action[self.action]]
        except KeyError as e:
            return [permission() for permission in self.permission_classes_by_action['default']]

    def get_queryset(self):
        # person = self.request.user
        queryset = Folder.objects.all()
        return queryset

    @action(detail=False, methods=['get'])
    def get_root_folders(self, request):
        person = self.request.user
        folders = person.folders.all().filter(parent=None)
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
        parents = []
        while folder != None:
            parents.insert(0, folder)
            folder = folder.parent

        serializer = SubFolderSerializer(parents, many=True)
        return Response(serializer.data)

    @action(methods=['post'], detail=True, url_name='copy_folder', url_path='copy_folder')
    def copy(self, request, pk):
        pass

    @action(methods=['post'], detail=True, url_name='move_folder', url_path='move_folder')
    def move(self, request, pk):
        pass

    @action(methods=['post'], detail=True, url_name='rename_folder', url_path='rename_folder')
    def rename(self, request, pk):
        pass
