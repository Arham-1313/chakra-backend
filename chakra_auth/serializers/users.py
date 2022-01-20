from rest_framework import serializers
from chakra_auth.models import ChakraUser


class ChakraUserSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)

    class Meta:
        model = ChakraUser
        fields = ['id', 'is_active', 'is_staff',
                  'is_chakra_admin', 'is_conf_admin', 'username', 'display_picture', 'email', 'full_name']
