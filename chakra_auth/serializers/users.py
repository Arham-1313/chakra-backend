from rest_framework import serializers

from chakra_auth.constants import JOSH_USER
from chakra_auth.models import ChakraUser
from chakra_auth.models.permission import Permission


class ChakraUserSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    is_josh_user = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = ChakraUser
        fields = [
            'id',
            'is_active',
            'is_staff',
            'is_chakra_admin',
            'is_conf_admin',
            'username',
            'display_picture',
            'email',
            'full_name',
            'is_josh_user',
        ]

    def get_is_josh_user(self, obj):
        return Permission.objects.filter(user=obj, role=JOSH_USER).exists()


class UserPickerSerializer(serializers.ModelSerializer):
    """The fields a user picker shows."""

    id = serializers.IntegerField(read_only=True)

    class Meta:
        model = ChakraUser
        fields = ['id', 'email', 'full_name']
