from django.db.models import fields
from rest_framework import serializers
from generator.models import XMLPage

class XMLPageSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    title = serializers.CharField()

    class Meta:
        """
        Meta class to specify what fields of the specified model needs to be sent in serialized data
        """
        model = XMLPage
        fields = ['id', 'title']
