from rest_framework import routers

from filemanager.views import FileView, FolderViewSet

router = routers.SimpleRouter()
router.register(r'folder', FolderViewSet, 'Folder')
router.register(r'files', FileView, 'file')

app_name = 'filemanager'

urlpatterns = []
urlpatterns += router.urls
