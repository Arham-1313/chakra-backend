from django.urls import path

from cms_auth import views

urlpatterns = [
    path('oauth_redirect', views.LoginAPIView.as_view(), name='oauth_redirect'),
]
