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
from confman.serializers import SubdomainRetrieveSerializer, SubdomainCreateSerializer
from confman.constants import APPROVED_STATUS, DECLINED_STATUS
from filemanager.permissions.folder import HasFolderOwnerPermission


class SubdomainViewset(ModelViewSet):

    serializer_class = SubdomainRetrieveSerializer
    queryset = Subdomain.objects.all()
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
        if self.action == 'create':
            return SubdomainCreateSerializer
        return SubdomainRetrieveSerializer

    def perform_create(self, serializer):
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        data = serializer.validated_data
        self.check_object_permissions(self.request, data.get('folder'))
        serializer.save()
        return Response({"status": "Request created"}, status=status.HTTP_202_ACCEPTED)

    @action(detail=True, methods=['get'])
    def approve(self, request, pk=None):
        # Approve request
        subdomainInstance = Subdomain.objects.get(pk=pk)
        subdomainInstance.approval_status = APPROVED_STATUS
        subdomainInstance.save(update_fields=['approval_status'])
        return Response({"status": "Request Approved"}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['get'])
    def reject(self, request, pk=None):
        # Reject request
        subdomainInstance = Subdomain.objects.get(pk=pk)
        subdomainInstance.approval_status = DECLINED_STATUS
        subdomainInstance.save(update_fields=['approval_status'])
        return Response({"status": "Request Rejected"}, status=status.HTTP_200_OK)
