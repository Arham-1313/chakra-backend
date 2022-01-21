import os

from django.db import models
from chakra_backend import settings

class Template(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        app_label = 'generator'
    
    def __str__(self):
        return f'{self.name}: {self.id}'

    @property
    def path(self):
        return os.path.join(settings.TEMPLATES_PATH, f'{self.name}.xml')
