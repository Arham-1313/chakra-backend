from django.db.models import fields
from rest_framework import serializers
from generator.models import EditLog
from cms_auth.serializers import CMSUserSerializer


class EditLogSerializer(serializers.ModelSerializer):
    """
    Serializer for edit log data from backend
    """
    id = serializers.IntegerField(read_only=True)
    user = CMSUserSerializer(read_only=True)
    action = serializers.CharField(source='get_action_display')

    class Meta:
        """
        Meta class to specify what fields of the specified model needs to be sent in serialized data
        """
        model = EditLog
        fields = '__all__'
