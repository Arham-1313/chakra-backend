from django.core.exceptions import ValidationError
from rest_framework import serializers
from rest_framework.serializers import ModelSerializer

from confman.constants import APPROVED_STATUS, PENDING_STATUS
from confman.models import Subdomain


class SubdomainRetrieveSerializer(ModelSerializer):
    """
    Serializer for the Subdomain model
    """

    id = serializers.IntegerField(read_only=True)
    user_name = serializers.CharField(source='requesting_person.full_name', default=None)
    user_email = serializers.EmailField(source='requesting_person.email', default=None)
    sub_domain = serializers.SerializerMethodField()
    approval_status = serializers.CharField(source='get_approval_status_display')

    class Meta:
        model = Subdomain
        fields = [
            'id',
            'user_name',
            'user_email',
            'sub_domain',
            'approval_status',
            'folder',
            'prev_shortname',
            'rejection_reason',
        ]
        read_only_fields = ['approval_status', 'folder', 'prev_shortname']

    def get_sub_domain(self, obj):
        return obj.subdomain


class SubdomainCreateOrUpdateSerializer(ModelSerializer):
    """
    Serializer for the Subdomain model
    """

    approval_status = serializers.HiddenField(default=PENDING_STATUS)
    requesting_person = serializers.HiddenField(default=serializers.CurrentUserDefault())
    prev_shortname = serializers.HiddenField(default=None)

    class Meta:
        model = Subdomain
        fields = [
            'shortname',
            'folder',
            'homepage',
            'approval_status',
            'requesting_person',
            'prev_shortname',
            'rejection_reason',
        ]

    def get_sub_domain(self, obj):
        return obj.subdomain

    def validate(self, attrs):
        data = super().validate(attrs)
        subdomainInstance = self.instance
        folder = data.get('folder', None)

        if subdomainInstance and not (folder is None or folder == subdomainInstance.folder):
            raise ValidationError(
                {
                    'error': "Folder for this subdomain can't be re-requested. \
                Create a new subdomain request instead"
                }
            )

        old_shortname = subdomainInstance and subdomainInstance.shortname
        prev_shortname = subdomainInstance and subdomainInstance.prev_shortname
        curr_shortname = data.get('shortname', None)

        if old_shortname and old_shortname == curr_shortname:
            data['approval_status'] = subdomainInstance.approval_status
        if curr_shortname and old_shortname != curr_shortname:
            prev_shortname = old_shortname
            # Hidden fields are skipped on partial updates, so set the status here as well.
            data['approval_status'] = PENDING_STATUS
        if subdomainInstance and subdomainInstance.approval_status == APPROVED_STATUS:
            data['prev_shortname'] = prev_shortname
        return data
