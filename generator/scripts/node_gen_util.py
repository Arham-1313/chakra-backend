from chakra_backend.settings import PERSONAL_ROOT
from filemanager.models import Folder
from generator.utils.validnodes_config import VALID_CHILDREN
from generator.constants import JOSH_USER_FOLDER, HTML_FOLDER, XML_FOLDER
from pathlib import Path
import sys
import os


html_folder = xml_folder = None

try:
    html_folder = Folder.objects.get(folder_name=HTML_FOLDER)
    xml_folder = Folder.objects.get(folder_name=XML_FOLDER)
    josh_folder = Folder.objects.get(folder_name=JOSH_USER_FOLDER)

except Folder.DoesNotExist:
    print("Create HTML, XML and JoshUsers as root folder in media directory")
    sys.exit()

for parent in [html_folder, xml_folder]:
    for key in VALID_CHILDREN.keys():
        f = Folder.objects.create(folder_name=key, parent=parent)
        path = os.path.join(PERSONAL_ROOT, f.relative_path)
        assets_path = os.path.join(path, "assets")
        os.makedirs(Path(assets_path))

        for subfolders in VALID_CHILDREN[key]:
            subf = Folder.objects.create(
                folder_name=subfolders, parent_id=f.id)
            path = os.path.join(PERSONAL_ROOT, subf.relative_path)
            assets_path = os.path.join(path, "assets")
            os.makedirs(Path(assets_path))
