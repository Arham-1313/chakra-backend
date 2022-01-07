from rest_framework import serializers
from cms_auth.models import CMSUser, Permission
from cms_auth.serializers import CMSUserSerializer
from filemanager.serializers import FileSerializer, RootFolderSerializer
from filemanager.models import File, Folder
from generator.models import XMLPage
from generator.serializers import XMLPageSerializer 

class PermissionSerializer(serializers.ModelSerializer):
    
    class GenericSerializer(serializers.RelatedField):
        def to_representation(self, value):
            if isinstance(value, XMLPage):
                return XMLPageSerializer(value).data
            elif isinstance(value, File):
                return FileSerializer(value).data
            elif isinstance(value, Folder):
                return RootFolderSerializer(value).data

    user = CMSUserSerializer(read_only=True)
    content_object = GenericSerializer(read_only=True)
    
    class Meta:
        model = Permission
        fields = ('id', 'user', 'role', 'content_object')
