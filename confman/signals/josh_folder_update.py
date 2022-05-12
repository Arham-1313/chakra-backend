import os
from string import Template

from confman.config import CONFIG_DIR, JOSHURL_TEMPLATE
from generator.constants import JOSH_USER_FOLDER
from django.apps import apps


def create_josh_config(sender, instance, **kwargs):
    Folder = apps.get_model('filemanager.folder')
    josh_folder = Folder.objects.get(parent=None, folder_name=JOSH_USER_FOLDER)
    parent = instance.parent
    if(parent != josh_folder):
        return

    config = CONFIG_DIR
    short_url_conf = f"{config}/josh-route.conf"
    if not os.path.exists(config):
        os.makedirs(config)

    f = open(short_url_conf, "w")

    configuration = ""
    folders = Folder.objects.filter(parent=josh_folder)

    template_handle = open(JOSHURL_TEMPLATE, "r")
    template = template_handle.read()
    t = Template(template=template)
    print(t)
    # Generate configuration
    for folder in folders:
        folder_name=folder.folder_name
        print(folder_name)
        configuration += t.substitute(folder_name=folder_name)
    f.write(configuration)
    f.close()
