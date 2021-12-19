import os

from rest_framework import serializers

from filemanager.models import Folder, File
# from filemanager.serializers.folder import SubFolderSerializer

class FileSerializer(serializers.Serializer):
    """
    Serializer for File object
    """

    path = serializers.ReadOnlyField()
    # folder = SubFolderSerializer()
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = File
        fields = '__all__'

    def get_file_url(self, obj):
        person = None
        request = self.context.get("request")
        if request and hasattr(request, "person"):
            person = request.person
        if(not obj.folder.filemanager.is_public):
            return obj.upload.name
        try:
            baseUrl = eval(obj.folder.filemanager.base_public_url)
            if obj.folder.root:
                root_folder_path = f"{obj.folder.root.get_path()}/"
            else:
                root_folder_path = f"{obj.folder.get_path()}/"
            remaining_path = obj.upload.name.split(root_folder_path, 1)[-1]
            path = os.path.join(baseUrl, remaining_path)
        except:
            baseUrl = ''
            remaining_path = obj.upload.name
            path = os.path.join(baseUrl, remaining_path)
        return path
