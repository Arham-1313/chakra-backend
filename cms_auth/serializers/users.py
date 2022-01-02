from rest_framework import serializers
from cms_auth.models import CMSUser


class CMSUserSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)

    class Meta:
        model = CMSUser
        fields = ['id', 'is_active', 'is_staff',
                  'is_cms_admin', 'is_conf_admin', 'username', 'display_picture']
