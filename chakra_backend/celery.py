import os

from celery import Celery

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chakra_backend.settings')

app = Celery('chakra_backend')

# Config is read from Django settings by name, so celery keys there
# must carry a CELERY_ prefix.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()
