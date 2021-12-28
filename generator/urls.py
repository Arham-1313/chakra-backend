from rest_framework import routers
from django.urls import include, path
from generator.views import PreviewDraftPageView, XMLPageViewset, ImageView, PublishPageView

router = routers.SimpleRouter()
router.register(r'xml_pages', XMLPageViewset, basename='pages')

urlpatterns = [
    path('preview/', PreviewDraftPageView.as_view(), name='preview'),
    path('publish_page/', PublishPageView.as_view(), name='publish_page'),
    path('image/', ImageView.as_view(), name='image'),
]

urlpatterns += router.urls
