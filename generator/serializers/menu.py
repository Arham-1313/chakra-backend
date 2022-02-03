from rest_framework import serializers

from generator.models import Menu


class MenuDetailSerializer(serializers.ModelSerializer):
    """
    Detail Serializer Class for Menu
    """

    def validate_menu(self, new_menu):
        initial_menu = self.instance.menu
        if initial_menu.keys() == new_menu.keys():
            return new_menu
        raise serializers.ValidationError("Menu cannot be updated")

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
