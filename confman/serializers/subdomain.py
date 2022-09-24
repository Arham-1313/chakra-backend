from rest_framework.serializers import ModelSerializer
from rest_framework import serializers

from confman.models import Subdomain
from confman.constants import PENDING_STATUS


class SubdomainRetrieveSerializer(ModelSerializer):
    """
    Serializer for the Subdomain model
    """
    id = serializers.IntegerField(read_only=True)
    user_name = serializers.CharField(source='requesting_person.full_name')
    user_email = serializers.EmailField(
        source='requesting_person.email')
    sub_domain = serializers.SerializerMethodField()
    approval_status = serializers.CharField(
        source='get_approval_status_display')

    class Meta:
        model = Subdomain
        fields = ['id', 'user_name', 'user_email',
                  'sub_domain', 'approval_status', 'folder', 'prev_shortname']
        read_only_fields = ['approval_status', 'folder']

    def get_sub_domain(self, obj):
        return obj.subdomain


class SubdomainCreateOrUpdateSerializer(ModelSerializer):
    """
    Serializer for the Subdomain model
    """
    approval_status = serializers.HiddenField(default=PENDING_STATUS)
    requesting_person = serializers.HiddenField(
        default=serializers.CurrentUserDefault())
    prev_shortname = serializers.HiddenField(default=None)

    class Meta:
        model = Subdomain
        fields = ['shortname',  'folder', 'homepage',
                  'approval_status', 'requesting_person', 'prev_shortname']

    def get_sub_domain(self, obj):
        return obj.subdomain
