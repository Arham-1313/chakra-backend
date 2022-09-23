from rest_framework import serializers
from rest_framework.serializers import ModelSerializer
from confman.models import Shorturl
from confman.models import Subdomain
from confman.serializers.subdomain import SubdomainRetrieveSerializer
from confman.constants import PENDING_STATUS


class ShortUrlRetrieveSerializer(ModelSerializer):
    user_name = serializers.CharField(
        source='requesting_person.full_name', read_only=True)
    user_email = serializers.EmailField(
        source='requesting_person.email', read_only=True)
    object_id = serializers.IntegerField(
        read_only=True)  # shouldn't it be an XMLPage
    subdomains = SubdomainRetrieveSerializer(many=True, read_only=True)
    url_type = serializers.CharField(read_only=True)

    class Meta:
        model = Shorturl
        fields = ['id', 'user_name', 'user_email',
                  'shorturl', 'url_type', 'subdomains', 'object_id']


class ShortUrlCreateSerializer(ModelSerializer):
    requesting_person = serializers.HiddenField(
        default=serializers.CurrentUserDefault())
    approval_status = serializers.HiddenField(default=PENDING_STATUS)
    object_id = serializers.IntegerField()
    # subdomains is a many to many field, handle this as a queryset in viewset

    class Meta:
        model = Shorturl
        fields = ['shorturl',  'url_type', 'approval_status',
                  'requesting_person', 'subdomains', 'object_id']
