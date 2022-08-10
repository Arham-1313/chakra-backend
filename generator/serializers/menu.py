import json

from rest_framework import serializers

from generator.models import Menu
from filemanager.utils.folder import folder_is_hindi


class MenuDetailSerializer(serializers.ModelSerializer):
    """
    Detail Serializer Class for Menu
    """

    def validate_menu(self, new_menu):
        initial_menu = json.loads(self.instance.menu)  # list is returned
        old_keys = []
        new_keys = []
        for menu_item in initial_menu:
            old_keys.append(list(menu_item.keys())[0])
        for menu_item in json.loads(new_menu):
            new_keys.append(list(menu_item.keys())[0])

        if old_keys != new_keys:
            raise serializers.ValidationError(
                "Menu is not same as initial menu")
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
        folder_name = obj.folder.folder_name
        if folder_is_hindi(obj.folder):
            return 'Hindi/' + folder_name
        return folder_name

    class Meta:
        model = Menu
        fields = ['id', 'folder']
        read_only_fields = ['id', 'folder']
