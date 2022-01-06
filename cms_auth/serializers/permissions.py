from rest_framework import serializers
from cms_auth.models import CMSUser, Permission
from cms_auth.serializers import CMSUserSerializer

class PermissionSerializer(serializers.ModelSerializer):
    
    user = CMSUserSerializer(read_only=True)

    class Meta:
        model = Permission
        fields = ('id', 'user', 'role')
