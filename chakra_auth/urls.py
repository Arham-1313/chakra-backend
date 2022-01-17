from rest_framework import routers
from django.contrib import admin
from django.urls import include, path
from chakra_auth.views import LoginAPIView, WhoAmIView, LogoutAPIView,UserListView, UserPermissionsViewset

router = routers.SimpleRouter()
router.register(r"user_permissions", UserPermissionsViewset, basename="user_permissions")

urlpatterns = [
    path('oauth_redirect/', LoginAPIView.as_view(), name='oauth_redirect'),
    path('logout/', LogoutAPIView.as_view(), name='logout'),
    path('whoami/', WhoAmIView.as_view(), name='whoami'),
    path('search_user/',UserListView.as_view(),name='searchuser'),
]

urlpatterns += router.urls
