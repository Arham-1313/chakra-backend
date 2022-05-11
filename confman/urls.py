from django.urls import path
from rest_framework import routers

from confman.views import *

urlpatterns = [
    path('request', SubdomainRequestView.as_view(), name='subdomain_request')
]

router = routers.SimpleRouter()

router.register(r'subdomains', SubdomainViewset)

urlpatterns += router.urls
