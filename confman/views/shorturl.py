from django.apps import apps
from django.db.models import Q
from django.template.loader import render_to_string

from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework import status

from chakra_auth.permissions.is_conf_admin import IsConfAdmin
from confman.constants import *
from confman.utils import _send_mail
from confman.serializers import ShortUrlCreateOrUpdateSerializer, ShortUrlRetrieveSerializer
from generator.permissions.page import IsNodeOrPageMaintainer
from confman.models import Shorturl
from django.core.exceptions import ValidationError

ChakraUser = apps.get_model('chakra_auth', 'ChakraUser')


class ShorturlViewSet(ModelViewSet):
    queryset = Shorturl.objects.all()
    serializer_class = ShortUrlRetrieveSerializer
    permission_classes_by_action = {
        'default': [IsAuthenticated],
        'list': [IsConfAdmin],
        'retrieve': [IsConfAdmin],
        'create': [IsNodeOrPageMaintainer],
        'update': [IsNodeOrPageMaintainer]
    }
    recipients = ChakraUser.objects.filter(is_conf_admin=True)

    def get_recipients(self):
        recipients = self.recipients

        if self.request.user.is_authenticated:
            self.recipients = recipients.filter(~Q(id=self.request.user.id))

        return self.recipients.values_list('email', flat=True).distinct()

    def get_permissions(self):
        try:
            return [permission() for permission in self.permission_classes_by_action[self.action]]
        except KeyError as e:
            permission_classes = self.permission_classes or self.permission_classes_by_action[
                'default']
            return [permission() for permission in permission_classes]

    def get_serializer_class(self):
        if self.action == 'create' or self.action == 'update':
            return ShortUrlCreateOrUpdateSerializer
        return ShortUrlRetrieveSerializer

    def generate_email_template(self, file, instance):
        message = render_to_string(f"email/shorturl/{file}.html", {
            'shorturl': instance,
            'page_link': instance.content_object.link,
            'conf_url': f"{CONFMAN_BASE_URL}/shorturls"
        })
        return message

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        obj = data.get('content_object')
        self.check_object_permissions(self.request, obj)

        data = {**data}
        qs_subdomains = set(data.get('subdomains'))
        data.pop('subdomains')
        shorturl = Shorturl.objects.create(**data)
        shorturl.subdomains.add(*qs_subdomains)
        shorturl.save()
        recipients = list(self.get_recipients())
        subject = SHORTURL_REQUEST_SUBJECT.format(
            page_link=shorturl.content_object.link
        )
        email_message = self.generate_email_template(
            file='request', instance=shorturl
        )
        _send_mail.delay(subject=subject,
                         template=email_message, recipients=recipients)

        headers = self.get_success_headers(serializer.data)
        return Response(
            serializer.data, status=status.HTTP_201_CREATED, headers=headers
        )

    def partial_update(self, request, *args, **kwargs):
        try:
            shorturl_obj = Shorturl.objects.get(pk=kwargs['pk'])
        except Shorturl.DoesNotExist:
            raise ValidationError('Invalid primary key for Shorturl')
        shorturl = request.data.get('shorturl', None)

        if shorturl == None or shorturl == shorturl_obj.shorturl:
            return super().partial_update(request, *args, **kwargs)
        prev_approval_status = shorturl_obj.approval_status
        try:
            shorturl_obj.approval_status = PENDING_STATUS
            shorturl_obj.save()
            response = super().partial_update(request, *args, **kwargs)
            recipients = list(self.get_recipients())
            subject = SHORTURL_REQUEST_SUBJECT.format(
                page_link=shorturl.content_object.link
            )
            email_message = self.generate_email_template(
                file='request', instance=shorturl
            )
            _send_mail.delay(subject=subject,
                             template=email_message, recipients=recipients)
            return response

        except ValidationError as e:
            shorturl_obj.approval_status = prev_approval_status
            shorturl_obj.save()
            raise e

    @action(detail=True, methods=['get'], permission_classes=[IsConfAdmin])
    def approve(self, request, pk=None):
        # Approve request
        shortUrlInstance = Shorturl.objects.get(pk=pk)
        shortUrlInstance.approval_status = APPROVED_STATUS
        shortUrlInstance.save(update_fields=['approval_status'])
        self.recipients |= ChakraUser.objects.filter(
            id=shortUrlInstance.requesting_person.id)
        recipients = list(self.get_recipients())
        subject = SHORTURL_APPROVAL_SUBJECT.format(
            page_link=shortUrlInstance.content_object.link
        )
        email_message = self.generate_email_template(
            file='approve', instance=shortUrlInstance
        )
        _send_mail.delay(subject=subject,
                         template=email_message, recipients=recipients)
        return Response({"status": "Request Approved"}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['get'], permission_classes=[IsConfAdmin])
    def reject(self, request, pk=None):
        # Reject request
        shortUrlInstance = Shorturl.objects.get(pk=pk)
        shortUrlInstance.approval_status = DECLINED_STATUS
        shortUrlInstance.save(update_fields=['approval_status'])
        self.recipients |= ChakraUser.objects.filter(
            id=shortUrlInstance.requesting_person.id)
        recipients = list(self.get_recipients())
        subject = SHORTURL_REJECT_SUBJECT.format(
            page_link=shortUrlInstance.content_object.link
        )
        email_message = self.generate_email_template(
            file='reject', instance=shortUrlInstance
        )
        _send_mail.delay(subject=subject,
                         template=email_message, recipients=recipients)
        return Response({"status": "Request Rejected"}, status=status.HTTP_200_OK)
