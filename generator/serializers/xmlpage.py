from django.db.models import fields
from django.template import context
from rest_framework import serializers
from generator.models import XMLPage


class XMLPageSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    title = serializers.CharField()
    status = serializers.SerializerMethodField()
    can_duplicate = serializers.SerializerMethodField()

    def get_status(self, obj):
        return 'draft' if obj.draft_file is not None else 'published'

    def get_can_duplicate(self, obj):
        request = self.context.get('request', None)
        if request is not None:
            user = request.user
            if user.is_chakra_admin is True:
                return True
            node_maintainers = obj.get_node_maintainers_permissions.values_list('user')
            if len(node_maintainers) > 0 and user.id in node_maintainers[0]:
                return True
        return False

    class Meta:
        """
        Meta class to specify what fields of the specified model needs to be sent in serialized data
        """
        model = XMLPage
        fields = ['id', 'title', 'status', 'can_duplicate']
