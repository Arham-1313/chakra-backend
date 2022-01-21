from rest_framework import routers
from django.urls import include, path
from generator.views import (
    PreviewDraftPageView,
    XMLPageViewset,
    ImageView,
    PublishPageView,
    HomePageView,
    NodeAPIView,
    TemplateAPIView
)
from generator.views.valid_nodes import ValidNodesApiView

router = routers.SimpleRouter()
router.register(r'xml_pages', XMLPageViewset, basename='pages')
# router.register(r'edit_logs', EditLogViewSet, basename='logs')

urlpatterns = [
    path('preview/', PreviewDraftPageView.as_view(), name='preview'),
    path('publish_page/', PublishPageView.as_view(), name='publish_page'),
    path('image/', ImageView.as_view(), name='image'),
    path('home/', HomePageView.as_view(), name='home'),
    path('valid_nodes/', ValidNodesApiView.as_view(), name='valid_nodes'),
    path('node/<pk>/', NodeAPIView.as_view(), name='node'),
    path('templates/', TemplateAPIView.as_view(), name='templates')
]

urlpatterns += router.urls
