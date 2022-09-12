from django.urls import path
from rest_framework import routers

from confman.views import SubdomainViewset
from confman.views.shorturl import ShorturlViewSet

urlpatterns = []

router = routers.SimpleRouter()

router.register(r'subdomains', SubdomainViewset, 'Subdomain')
router.register(r'shorturls', ShorturlViewSet, 'Subdomain')

urlpatterns += router.urls
