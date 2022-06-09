from rest_framework.generics import RetrieveAPIView
from filemanager.models import Folder
from generator.serializers import NodeSerializer
from generator.permissions.node import HasNodePermission


class NodeAPIView(RetrieveAPIView):
    permission_classes = [HasNodePermission]
    serializer_class = NodeSerializer
    queryset = Folder.objects.all()
