from urllib.parse import urlparse
from django.contrib.contenttypes.models import ContentType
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
    serializer_class = ShortUrlRetrieveSerializer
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

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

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
        except (XMLPage.DoesNotExist, Folder.DoesNotExist) as _:
            return Response({"error": "Invalid Object Id"}, status=status.HTTP_400_BAD_REQUEST)

        if url_type == JOSH_SHORT_URL and obj.parent.folder_name != JOSH_USER_FOLDER:
            return Response({"error": "Not a valid Josh User"}, status=status.HTTP_400_BAD_REQUEST)

        self.check_object_permissions(self.request, obj)

        data = {**data}
        qs_subdomains = set(data.get('subdomains'))
        data.pop('object_id')
        data.pop('subdomains')
        xml_folder, _ = Folder.objects.get_or_create(
            folder_name=XML_FOLDER, parent=None)
        iitr_base_domain = Subdomain.objects.get(
            folder=xml_folder, shortname=urlparse(IITR_BASE_WEBSITE).netloc)
        qs_subdomains.add(iitr_base_domain)
        shorturl = Shorturl.objects.create(content_object=obj, **data)
        shorturl.subdomains.add(*qs_subdomains)
        shorturl.save()
        headers = self.get_success_headers(serializer.data)
        return Response(
            serializer.data, status=status.HTTP_201_CREATED, headers=headers
        )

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
