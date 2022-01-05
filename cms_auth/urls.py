from django.contrib import admin
from django.urls import include, path
from cms_auth.views import LoginAPIView, WhoAmIView, LogoutAPIView,UserListView

urlpatterns = [
    path('oauth_redirect/', LoginAPIView.as_view(), name='oauth_redirect'),
    path('logout/', LogoutAPIView.as_view(), name='logout'),
    path('whoami/', WhoAmIView.as_view(), name='whoami'),
    path('search_user/',UserListView.as_view(),name='searchuser'),
]
