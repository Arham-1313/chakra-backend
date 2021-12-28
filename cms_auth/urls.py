from django.contrib import admin
from django.urls import include, path
from cms_auth.views import LoginAPIView,CheckLoginAPIView, WhoAmIView, LogoutAPIView

urlpatterns = [
    path('oauth_redirect', LoginAPIView.as_view(), name='oauth_redirect'),
    path('check_login', CheckLoginAPIView.as_view(), name='checkLogin'),
    path('logout', LogoutAPIView.as_view(), name='logout'),
    path('whoami', WhoAmIView.as_view(), name='whoami'),
]
