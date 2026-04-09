from rest_framework.generics import RetrieveAPIView

from filemanager.models import Folder
from generator.permissions.node import HasNodePermission
from generator.serializers import NodeSerializer


class NodeAPIView(RetrieveAPIView):
    permission_classes = [HasNodePermission]
    serializer_class = NodeSerializer
    queryset = Folder.objects.all()
