import os
from string import Template

from confman.config import SHORT_URL_DIR, JOSHURL_TEMPLATE
from confman.constants import APPROVED_STATUS
from generator.constants import JOSH_USER_FOLDER
from django.dispatch import receiver
from django.db.models.signals import post_save
from django.apps import apps


def create_josh_config(sender, instance, **kwargs):
    Folder = apps.get_model('filemanager.folder')
    josh_folder = Folder.objects.get(parent=None, folder_name=JOSH_USER_FOLDER)
    if instance and instance.parent != josh_folder:
        return
    short_url_conf = f"{SHORT_URL_DIR}/josh-route.conf"
    if not os.path.exists(SHORT_URL_DIR):
        os.makedirs(SHORT_URL_DIR)

    f = open(short_url_conf, "w")

    configuration = ""
    folders = Folder.objects.filter(parent=josh_folder)

    template_handle = open(JOSHURL_TEMPLATE, "r")
    template = template_handle.read()
    t = Template(template=template)
    for folder in folders:
        folder_name = folder.folder_name
        configuration += t.substitute(folder_name=folder_name)
    f.write(configuration)
    f.close()
