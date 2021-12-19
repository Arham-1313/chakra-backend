import os

from rest_framework import serializers

from filemanager.models import Folder, File
# from filemanager.serializers.folder import SubFolderSerializer

class FileSerializer(serializers.ModelSerializer):
    """
    Serializer for File object
    """

    path = serializers.ReadOnlyField()

    class Meta:
        model = File
        fields = '__all__'

