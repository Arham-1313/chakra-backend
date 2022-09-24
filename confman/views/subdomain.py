from rest_framework.decorators import action
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from rest_framework.viewsets import ModelViewSet

from chakra_auth.permissions import IsChakraAdmin, IsConfAdmin
from chakra_auth.models import Permission
from chakra_auth.constants import NODE_MAINTAINER
from confman.models import Subdomain
from confman.serializers import SubdomainRetrieveSerializer, SubdomainCreateOrUpdateSerializer
from confman.constants import APPROVED_STATUS, DECLINED_STATUS
from filemanager.models.folder import Folder
from filemanager.permissions.folder import HasFolderOwnerPermission


class SubdomainViewset(ModelViewSet):

    serializer_class = SubdomainRetrieveSerializer
    queryset = Subdomain.objects.all().select_related('folder')
    permission_classes_by_action = {
        'default': [IsAuthenticated],
        'list': [IsConfAdmin],
        'create': [HasFolderOwnerPermission]
    }

    def get_permissions(self):
        try:
            return [permission() for permission in self.permission_classes_by_action[self.action]]
        except KeyError as e:
            return [permission() for permission in self.permission_classes_by_action['default']]

    def get_serializer_class(self):
        if self.action == 'create' or self.action == 'update':
            return SubdomainCreateOrUpdateSerializer
        return SubdomainRetrieveSerializer

    def perform_create(self, serializer):
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        data = serializer.validated_data
        self.check_object_permissions(self.request, data.get('folder'))
        serializer.save()
        return Response({"status": "Request created"}, status=status.HTTP_202_ACCEPTED)

    @action(detail=True, methods=['get'], permission_classes=[IsConfAdmin])
    def approve(self, request, pk=None):
        # Approve request
        subdomainInstance = Subdomain.objects.get(pk=pk)
        subdomainInstance.approval_status = APPROVED_STATUS
        subdomainInstance.save(update_fields=['approval_status'])
        return Response({"status": "Request Approved"}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['get'], permission_classes=[IsConfAdmin])
    def reject(self, request, pk=None):
        # Reject request
        subdomainInstance = Subdomain.objects.get(pk=pk)
        subdomainInstance.approval_status = DECLINED_STATUS
        subdomainInstance.save(update_fields=['approval_status'])
        return Response({"status": "Request Rejected"}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['get'], permission_classes=[])
    def get_folder_subdomains(self, request, pk=None):
        try:
            folder = Folder.objects.get(pk=pk)
        except Folder.DoesNotExist:
            return Response({"error": "Folder does not exist for this id"}, status=status.HTTP_404_NOT_FOUND)
        if request.user not in folder.maintainers:
            return Response({"error": "User requesting is not a maintainer"}, status=status.HTTP_400_BAD_REQUEST)
        qs = Subdomain.objects.none()
        while folder.parent.parent is not None:
            qs |= folder.subdomains
            folder = folder.parent
        qs |= folder.subdomains
        qs.filter(approval_status=APPROVED_STATUS)
        return Response({"subdomains": SubdomainRetrieveSerializer(qs, many=True)})
