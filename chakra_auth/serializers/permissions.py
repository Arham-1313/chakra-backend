from rest_framework import serializers
from chakra_auth.models import ChakraUser, Permission
from chakra_auth.serializers import ChakraUserSerializer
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

    user = ChakraUserSerializer(read_only=True)
    content_object = GenericSerializer(read_only=True)
    
    class Meta:
        model = Permission
        fields = ('id', 'user', 'role', 'content_object')
