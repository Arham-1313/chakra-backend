from django.db.models import Q

from rest_framework import serializers

from filemanager.models import Folder
from generator.models import XMLPage

from generator.serializers import XMLPageSerializer


class SubNodeFolderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Folder
        fields = ['id', 'folder_name']


class NodeSerializer(serializers.ModelSerializer):
    """
    """
    pages = serializers.SerializerMethodField()
    folders = serializers.SerializerMethodField()

    def get_folders(self, obj):
        children = obj.folders.all()
        serializers = SubNodeFolderSerializer(children, many=True)
        return serializers.data

    def get_pages(self, obj):
        request = self.context.get('request', None)
        files = obj.files.all()
        pages = XMLPage.objects.filter(
            Q(file__in=files) | Q(draft_file__in=files))
        if request.user.is_chakra_admin is not True:
            permitted_pages = set()
            for page in pages:
                if request.user.id in page.maintainers.values_list('user', flat=True):
                    permitted_pages.add(page)
        else:
            permitted_pages = pages
        serializers = XMLPageSerializer(
            permitted_pages, many=True, context=self.context)

        return serializers.data

    class Meta:
        model = Folder
        fields = '__all__'
