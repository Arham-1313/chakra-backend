from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated

from generator.models import Template
from generator.serializers import TemplateSerializer


class TemplateAPIView(ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = TemplateSerializer
    queryset = Template.objects.all()
