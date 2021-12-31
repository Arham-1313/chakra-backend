from django.urls import path

from rest_framework import routers

from filemanager.views import FolderViewSet, FileView

router = routers.SimpleRouter()
router.register(r'folder', FolderViewSet, 'Folder')
router.register(r'files', FileView, 'file')

app_name = 'filemanager'

urlpatterns = []
urlpatterns += router.urls
