from rest_framework.generics import RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from filemanager.models import Folder
from filemanager.permissions.folder import HasFolderOwnerPermission
from generator.serializers import NodeSerializer


class NodeAPIView(RetrieveAPIView):
    permission_classes = [IsAuthenticated, HasFolderOwnerPermission]
    serializer_class=NodeSerializer
    queryset=Folder.objects.all()

