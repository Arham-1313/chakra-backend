import json

from rest_framework import serializers

from filemanager.utils.folder import folder_is_hindi
from generator.models import Menu


def validate_tab(title, item):
    """
    Raise if a main tab would break the Menu Editor or the transpiler, which cannot
    publish any page of a site when a main tab's hidden value is not 'True' or 'False'
    """
    if not title.strip():
        raise serializers.ValidationError('A tab name cannot be empty')
    if not isinstance(item, dict) or not isinstance(item.get('link'), str):
        raise serializers.ValidationError(f'The tab "{title}" needs a link')
    if item.setdefault('hidden', 'False') not in ('True', 'False'):
        raise serializers.ValidationError(f'The tab "{title}" must have hidden set to "True" or "False"')
    if not isinstance(item.setdefault('sub_menu', []), list):
        raise serializers.ValidationError(f'The sub menu of "{title}" must be a list')
    validate_sub_menu(title, item['sub_menu'])


def validate_sub_menu(parent, items):
    """
    Raise if an item under a tab isn't one the Menu Editor can show. Unlike a tab,
    an item is saved as it came: `hidden` and `sub_menu` are checked only if given
    """
    for entry in items:
        if not isinstance(entry, dict) or len(entry) != 1:
            raise serializers.ValidationError(f'The sub menu of "{parent}" must be a list of items')
        title, item = next(iter(entry.items()))
        if not title.strip():
            raise serializers.ValidationError(f'An item under "{parent}" has no name')
        if not isinstance(item, dict) or not isinstance(item.get('link'), str):
            raise serializers.ValidationError(f'The item "{title}" needs a link')
        if 'hidden' in item and item['hidden'] not in ('True', 'False'):
            raise serializers.ValidationError(f'The item "{title}" must have hidden set to "True" or "False"')
        if 'sub_menu' in item:
            if not isinstance(item['sub_menu'], list):
                raise serializers.ValidationError(f'The sub menu of "{title}" must be a list')
            validate_sub_menu(title, item['sub_menu'])


class MenuDetailSerializer(serializers.ModelSerializer):
    """
    Detail Serializer Class for Menu
    """

    def validate_menu(self, new_menu):
        tabs = json.loads(new_menu)
        if not isinstance(tabs, list) or any(not isinstance(tab, dict) or len(tab) != 1 for tab in tabs):
            raise serializers.ValidationError('The menu must be a list of tabs')

        titles = set()
        for tab in tabs:
            title, item = next(iter(tab.items()))
            validate_tab(title, item)
            if title.strip() in titles:
                raise serializers.ValidationError(f'There are two tabs named "{title.strip()}"')
            titles.add(title.strip())
        return json.dumps(tabs)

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
