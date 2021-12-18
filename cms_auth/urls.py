from django.urls import path, include
from rest_framework import routers

from cms_auth.views import LoginAPIView, PreviewDraftPageView, XMLPageViewset, ImageUploadView, PublishPageView

router = routers.SimpleRouter()
router.register(r'xml_pages', XMLPageViewset, basename='pages')

urlpatterns = [
    path('', include(router.urls)),
    path('oauth_redirect/', LoginAPIView.as_view(), name='oauth_redirect'),
    path('preview/', PreviewDraftPageView.as_view(), name='preview'),
    path('publish_page/', PublishPageView.as_view(), name='publish_page'),
    path('upload_image/', ImageUploadView.as_view(), name='upload_image'),
]
