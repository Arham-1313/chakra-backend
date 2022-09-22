from urllib.parse import urlparse
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework import status

from chakra_auth.permissions.is_conf_admin import IsConfAdmin
from confman.constants import APPROVED_STATUS, DECLINED_STATUS, JOSH_SHORT_URL
from confman.models import Subdomain
from confman.serializers.shorturl import ShortUrlCreateSerializer, ShortUrlRetrieveSerializer
from filemanager.models import Folder
from generator.constants import JOSH_USER_FOLDER, XML_FOLDER
from generator.models.page import XMLPage
from generator.permissions.page import IsNodeOrPageMaintainer
from confman.models import Shorturl
from chakra_backend.settings import IITR_BASE_WEBSITE


class ShorturlViewSet(ModelViewSet):
    queryset = Shorturl.objects.all()
    permission_classes_by_action = {
        'default': [IsAuthenticated],
        'list': [IsConfAdmin],
        'create': [IsNodeOrPageMaintainer]
    }

    def get_permissions(self):
        try:
            return [permission() for permission in self.permission_classes_by_action[self.action]]
        except KeyError as e:
            return [permission() for permission in self.permission_classes_by_action['default']]

    def get_serializer_class(self):
        if self.action == 'create':
            return ShortUrlCreateSerializer
        return ShortUrlRetrieveSerializer

    def perform_create(self, serializer):
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        data = serializer.validated_data
        object_id = data.get('object_id')
        url_type = data.get('url_type')
        try:
            if url_type == JOSH_SHORT_URL:
                obj = Folder.objects.get(id=object_id)
            else:
                obj = XMLPage.objects.get(id=object_id)
        except XMLPage.DoesNotExist or Folder.DoesNotExist:
            return Response({"error": "Invalid Object Id"}, status=status.HTTP_400_BAD_REQUEST)

        if url_type == JOSH_SHORT_URL and obj.parent.folder_name != JOSH_USER_FOLDER:
            return Response({"error": "Not a valid Josh User"}, status=status.HTTP_400_BAD_REQUEST)

        self.check_object_permissions(self.request, obj)
        qs_subdomains = data.get('subdomains')
        xml_folder, _ = Folder.objects.get_or_create(
            folder_name=XML_FOLDER, parent=None)
        iitr_base_domain = Subdomain.objects.get(
            folder=xml_folder, shortname=urlparse(IITR_BASE_WEBSITE).netloc)
        qs_subdomains |= iitr_base_domain
        qs_subdomains = qs_subdomains.distinct()
        serializer.validated_data['subdomains'] = qs_subdomains
        serializer.save()
        return Response({"status": "Request created"}, status=status.HTTP_202_ACCEPTED)

    @action(detail=True, methods=['get'], permission_classes=[IsConfAdmin])
    def approve(self, request, pk=None):
        # Approve request
        shortUrlInstance = Shorturl.objects.get(pk=pk)
        shortUrlInstance.approval_status = APPROVED_STATUS
        shortUrlInstance.save(update_fields=['approval_status'])
        return Response({"status": "Request Approved"}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['get'], permission_classes=[IsConfAdmin])
    def reject(self, request, pk=None):
        # Reject request
        shortUrlInstance = Shorturl.objects.get(pk=pk)
        shortUrlInstance.approval_status = DECLINED_STATUS
        shortUrlInstance.save(update_fields=['approval_status'])
        return Response({"status": "Request Rejected"}, status=status.HTTP_200_OK)
