from rest_framework import serializers

from generator.models import Footer
from filemanager.models import Folder


class FooterSerializer(serializers.ModelSerializer):
    """
    Serializer for Footer model - used for CRUD operations
    """
    folder_name = serializers.CharField(source='folder.folder_name', read_only=True)
    folder_path = serializers.CharField(source='folder.relative_path', read_only=True)

    class Meta:
        model = Footer
        fields = [
            'id',
            'folder',
            'folder_name',
            'folder_path',
            'contact_name',
            'contact_phone',
            'contact_email',
        ]
        read_only_fields = ['id', 'folder_name', 'folder_path']


class FooterListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for listing Footer configs
    """
    folder_name = serializers.CharField(source='folder.folder_name', read_only=True)
    folder_path = serializers.CharField(source='folder.relative_path', read_only=True)

    class Meta:
        model = Footer
        fields = [
            'id',
            'folder',
            'folder_name',
            'folder_path',
        ]


class FooterConfigSerializer(serializers.Serializer):
    """
    Serializer for footer config response (used in render endpoint)
    """
    contact_name = serializers.CharField(allow_null=True, allow_blank=True)
    contact_phone = serializers.CharField(allow_null=True, allow_blank=True)
    contact_email = serializers.EmailField(allow_null=True, allow_blank=True)
    is_custom = serializers.BooleanField(default=False)
