from rest_framework import serializers

from generator.models import Template


class TemplateSerializer(serializers.ModelSerializer):
    
    class Meta:
        """
        Meta class to specify what fields of the specified model needs to be sent in serialized data
        """
        model = Template
        fields = '__all__'
