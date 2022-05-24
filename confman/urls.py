from django.urls import path
from rest_framework import routers

from confman.views import SubdomainViewset

urlpatterns = []

router = routers.SimpleRouter()

router.register(r'subdomains', SubdomainViewset, 'Subdomain')

urlpatterns += router.urls
