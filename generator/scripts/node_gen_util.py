from filemanager.models import Folder
from generator.utils.validnodes_config import VALID_CHILDREN
import sys

html_folder = xml_folder = None

try:
    html_folder = Folder.objects.get(folder_name='HTML')
    xml_folder = Folder.objects.get(folder_name='XML')

except Folder.DoesNotExist:
    print("Create HTML and XML as root folder in media directory")
    sys.exit()

for parent in [html_folder, xml_folder]:
    for key in VALID_CHILDREN.keys():
        f = Folder.objects.create(folder_name=key, parent=parent)
        for subfolders in VALID_CHILDREN[key]:
            subf = Folder.objects.create(
                folder_name=subfolders, parent_id=f.id)
            Folder.objects.create(folder_name="assets", parent_id=subf.id)
