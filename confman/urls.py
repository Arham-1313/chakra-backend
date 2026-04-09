from django.urls import path
from rest_framework import routers

from confman.views import ShortURLFacultyProfile, SubdomainViewset
from confman.views.shorturl import ShorturlViewSet

urlpatterns = [
    path('faculty_shorturls/', ShortURLFacultyProfile.as_view()),
]

router = routers.SimpleRouter()

router.register(r'subdomains', SubdomainViewset, 'Subdomain')
router.register(r'shorturls', ShorturlViewSet, 'Subdomain')

urlpatterns += router.urls
