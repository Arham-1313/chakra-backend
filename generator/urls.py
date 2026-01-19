from rest_framework import routers
from django.urls import include, path
from generator.permissions.publish import FacultyProfilePermission
from generator.views import (
    PreviewDraftPageView,
    XMLPageViewset,
    ImageView,
    PublishPageView,
    HomePageView,
    NodeAPIView,
    TemplateAPIView,
    MenuViewSet,
    PublishFacultyProfileView,
    PublishAllPageView,
    PollStateAPIView,
    KeyWordsFacultyProfileView,
    FooterViewSet,
)
from generator.views.valid_nodes import ValidNodesApiView

router = routers.SimpleRouter()
router.register(r'xml_pages', XMLPageViewset, basename='pages'),
router.register(r'menu', MenuViewSet, basename='menu')
router.register(r'footer', FooterViewSet, basename='footer')

urlpatterns = [
    path('preview/', PreviewDraftPageView.as_view(), name='preview'),
    path('publish_page/', PublishPageView.as_view(), name='publish_page'),
    path('publish_all/', PublishAllPageView.as_view(), name='publish_all'),
    path('poll_state/', PollStateAPIView.as_view(), name='poll_state'),
    path('publish_faculty_profile/', PublishFacultyProfileView.as_view(),
         name='publish_faculty_profile'),
    path('image/', ImageView.as_view(), name='image'),
    path('home/', HomePageView.as_view(), name='home'),
    path('valid_nodes/', ValidNodesApiView.as_view(), name='valid_nodes'),
    path('node/<pk>/', NodeAPIView.as_view(), name='node'),
    path('templates/', TemplateAPIView.as_view(), name='templates'),
    path('keywords/', KeyWordsFacultyProfileView.as_view(), name='keywords'),
]

urlpatterns += router.urls

"""
d = {

    Acads: {
        link: www.google.com/apple,
        Sub Menu 1: { 
            link: something,
        }

    },
    CSE: {
        link: www.google.com/apple,
        Sub Menu 2: { 
            link: something,
        }

    },
    DEPT: {
        link: www.google.com/apple,
        Sub Menu 3: { 
            link: something,
        }
    }
}
"""
