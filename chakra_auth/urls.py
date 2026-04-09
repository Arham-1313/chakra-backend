from django.urls import path
from rest_framework import routers

from chakra_auth.views import LoginAPIView, LogoutAPIView, UserListView, UserPermissionsViewset, WhoAmIView

router = routers.SimpleRouter()
router.register(r'user_permissions', UserPermissionsViewset, basename='user_permissions')

urlpatterns = [
    path('oauth_redirect/', LoginAPIView.as_view(), name='oauth_redirect'),
    path('logout/', LogoutAPIView.as_view(), name='logout'),
    path('whoami/', WhoAmIView.as_view(), name='whoami'),
    path('search_user/', UserListView.as_view(), name='searchuser'),
]

urlpatterns += router.urls
