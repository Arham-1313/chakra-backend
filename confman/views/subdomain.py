from rest_framework.decorators import action
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from rest_framework.viewsets import ModelViewSet

from chakra_auth.permissions import IsChakraAdmin
from chakra_auth.models import Permission
from chakra_auth.constants import NODE_MAINTAINER
from confman.models import Subdomain
from confman.serializers import SubdomainSerializer


class SubdomainRequestView(APIView):
    """
    View to request a subdomain for a directory.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request, format=None):
        serializer = SubdomainSerializer(data=request.data)

        if serializer.is_valid():
            data = serializer.validated_data
            user_permissions = Permission.objects.filter(
                user=request.user,
                path=data["directory_path"],
                role=NODE_MAINTAINER
            )

            if request.user.is_conf_admin or request.user.is_cms_admin or user_permissions:

                # User can request for a sub-domain change
                # An email should be sent to all the CMS Admins and CMS Conf Admins
                serializer.save()
                return Response({"status": "Request created"}, status=status.HTTP_202_ACCEPTED)

            return Response({"status": "Insufficient access level"}, status=status.HTTP_403_FORBIDDEN)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class SubdomainViewset(ModelViewSet):

    serializer_class = SubdomainSerializer
    queryset = Subdomain.objects.all()
    permission_classes = [
        IsChakraAdmin
    ]

    def perform_create(self, serializer):
        serializer.save()
        create_subdomain_configuration()

    def perform_update(self, serializer):
        serializer.save()
        create_subdomain_configuration()

    def perform_destroy(self, instance):
        instance.delete()
        create_subdomain_configuration()

    @action(detail=True, methods=['get'])
    def approve(self, request, pk=None):
        # Approve request
        subdomainInstance = Subdomain.objects.get(pk=pk)
        subdomainInstance.isApproved = True
        subdomainInstance.save(update_fields=['isApproved'])
        return Response({"status": "Request Approved"}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['get'])
    def reject(self, request, pk=None):
        # Reject request
        subdomainInstance = Subdomain.objects.get(pk=pk)
        subdomainInstance.isApproved = False
        subdomainInstance.save(update_fields=['isApproved'])
        return Response({"status": "Request Rejected"}, status=status.HTTP_200_OK)
