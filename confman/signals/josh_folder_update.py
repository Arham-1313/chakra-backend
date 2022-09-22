import os
from string import Template

from confman.config import CONFIG_DIR, JOSHURL_TEMPLATE
from confman.constants import APPROVED_STATUS
from confman.models import Shorturl
from generator.constants import JOSH_USER_FOLDER
from django.dispatch import receiver
from django.db.models.signals import post_save
from django.apps import apps


@receiver(post_save, sender=Shorturl)
def create_josh_config(sender, instance, **kwargs):
    if not instance.approval_status == APPROVED_STATUS:
        return
    Folder = apps.get_model('filemanager.folder')
    josh_folder = Folder.objects.get(parent=None, folder_name=JOSH_USER_FOLDER)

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
    for folder in folders:
        folder_name = folder.folder_name
        configuration += t.substitute(folder_name=folder_name)
    f.write(configuration)
    f.close()
