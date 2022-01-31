import os

from rest_framework import serializers

from filemanager.models import Folder, File
from filemanager.serializers.file import FileSerializer
from filemanager.utils.sanitize_filename import sanitize

class SubFolderSerializer(serializers.ModelSerializer):

    class Meta:
        model = Folder
        fields = '__all__'


class FolderSerializer(serializers.ModelSerializer):
    """
    Serializer for Folder object
    """

    files = FileSerializer(many=True,  read_only=True)
    folders = SubFolderSerializer(read_only=True, many=True)
    is_website_uploadable = serializers.CharField(read_only=True)

    def validate_folder_name(self,value):
        value = sanitize(value)
        return value

    class Meta:
        model = Folder
        fields = '__all__'


class RootFolderSerializer(serializers.ModelSerializer):

    path = serializers.SerializerMethodField()

    class Meta:
        model = Folder
        fields = '__all__'

    # this is done for get_all_folders view in permission.py
    def get_path(self, obj):
        return obj.relative_path.strip('XML/')
