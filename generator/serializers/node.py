from django.db.models import Q

from rest_framework import serializers

from filemanager.models import Folder
from generator.models import XMLPage
from filemanager.serializers.folder import SubFolderSerializer

from generator.serializers import XMLPageSerializer


class NodeSerializer(serializers.ModelSerializer):
    """
    """
    pages = serializers.SerializerMethodField()
    folders = serializers.SerializerMethodField()

    def get_folders(self, obj):
        children = obj.folders.all()

        serializers = NodeSerializer(children, many=True, context=self.context)
        return serializers.data

    def get_pages(self, obj):
        # _context = { 'request': self.context.get('request', None)}
        files = obj.files.all()
        pages = XMLPage.objects.filter(
            Q(file__in=files) | Q(draft_file__in=files))       
        serializers = XMLPageSerializer(pages, many=True, context=self.context)        

        return serializers.data

    class Meta:
        model = Folder
        fields = '__all__'
