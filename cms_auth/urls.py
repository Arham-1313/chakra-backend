from django.urls import path
from rest_framework import routers

from cms_auth.views import LoginAPIView

router = routers.SimpleRouter()

urlpatterns = [
    path('oauth_redirect/', LoginAPIView.as_view(), name='oauth_redirect'),
]
