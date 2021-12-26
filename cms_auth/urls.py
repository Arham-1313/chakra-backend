from django.contrib import admin
from django.urls import include, path
from rest_framework import routers
from cms_auth.views import LoginAPIView, PreviewDraftPageView, XMLPageViewset, ImageView, PublishPageView, check_login

router = routers.SimpleRouter()
router.register(r'xml_pages', XMLPageViewset, basename='pages')

urlpatterns = [
    path('', include(router.urls)),
    path('oauth_redirect/', LoginAPIView.as_view(), name='oauth_redirect'),
    path('check_login', check_login, name='checkLogin'),
    path('preview/', PreviewDraftPageView.as_view(), name='preview'),
    path('publish_page/', PublishPageView.as_view(), name='publish_page'),
    path('image/', ImageView.as_view(), name='image'),
]
