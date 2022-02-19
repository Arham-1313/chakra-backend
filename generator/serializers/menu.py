import json

from rest_framework import serializers

from generator.models import Menu


class MenuDetailSerializer(serializers.ModelSerializer):
    """
    Detail Serializer Class for Menu
    """

    def validate_menu(self, new_menu):
        initial_menu = json.loads(self.instance.menu)

        if json.loads(new_menu).keys() != initial_menu.keys():
            raise serializers.ValidationError("Menu is same as initial menu")
        return new_menu        
    class Meta:
        model = Menu
        fields = ['id', 'menu']
        read_only_fields = ['id']


class MenuListSerializer(serializers.ModelSerializer):
    """
    List serializer class for Menu
    """

    folder = serializers.SerializerMethodField()

    def get_folder(self, obj):
        return obj.folder.folder_name

    class Meta:
        model = Menu
        fields = ['id', 'folder']
        read_only_fields = ['id', 'folder']
