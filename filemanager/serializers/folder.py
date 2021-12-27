import os

from rest_framework import serializers

from filemanager.models import Folder, File
from filemanager.serializers.file import FileSerializer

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

    class Meta:
        model = Folder
        fields = '__all__'


class RootFolderSerializer(serializers.ModelSerializer):

    class Meta:
        model = Folder
        fields = '__all__'
