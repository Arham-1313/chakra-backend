from django.urls import path, include
from rest_framework import routers

from cms_auth.views import LoginAPIView, PreviewDraftPageView, PageViewSet, ImageUploadView

router = routers.SimpleRouter()
router.register(r'pages', PageViewSet, basename='pages')

urlpatterns = [
    path('', include(router.urls)),
    path('oauth_redirect/', LoginAPIView.as_view(), name='oauth_redirect'),
    path('preview/', PreviewDraftPageView.as_view(), name='preview'),
    path('upload-image/', ImageUploadView.as_view(), name='upload-image'),
]
