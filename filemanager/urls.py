from django.urls import path

from rest_framework import routers

from filemanager.views import FolderViewSet, FileView, FileAccessView

router = routers.SimpleRouter()
router.register(r'folder', FolderViewSet, 'Folder')
router.register(r'files', FileView, 'file')

app_name = 'filemanager'

urlpatterns = [
    path(r'media_files/', FileAccessView.as_view()),
]
urlpatterns += router.urls