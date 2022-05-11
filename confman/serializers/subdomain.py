from rest_framework.serializers import ModelSerializer

from confman.models import Subdomain


class SubdomainSerializer(ModelSerializer):
    """
    Serializer for the Subdomain model
    """
    class Meta:
        model = Subdomain
        fields = [
            'id',
            'directory_path',
            'subdomain',
            'isApproved'
        ]
        read_only_fields = ['isApproved']
