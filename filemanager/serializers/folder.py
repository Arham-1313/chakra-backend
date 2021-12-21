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

    def create(self, validated_data):
        """
        Create a new Folder instance from the validated data, adding person
        :param validated_data: the validated data passed to the serializer
        :return: the newly-created Folder instance
        """

        user = self.context.get('request').user
        application = super().create(validated_data)
        application.person.add(user)
        return application


class RootFolderSerializer(serializers.ModelSerializer):

    class Meta:
        model = Folder
        fields = '__all__'
