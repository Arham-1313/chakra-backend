import os
import shutil
from string import Template
from django.apps import apps
from confman.config import BASE_WEBSITE_PATH, JOSH_BASE_WEBSITE_PATH, SHORT_URL_DIR, SUBDOMAIN_DIR, JOSH_SUBDOMAIN_DIR, JOSH_SUBDOMAIN_TEMPLATE, SUBDOMAIN_TEMPLATE, CERTIFICATE_FILE, CERTIFICATE_KEY, CERTIFICATE_CHAIN, CONFIG_DIR
from confman.constants import APPROVED_STATUS
from generator.constants import JOSH_USER_FOLDER
# iitr.conf already has its short urls included, so that is not considered seperately in the template


def is_josh(folder):
    Folder = apps.get_model('filemanager.Folder')
    josh_folder = Folder.objects.get(parent=None, folder_name=JOSH_USER_FOLDER)
    return (folder.parent == josh_folder)


def delete_configuration_util(instance, is_prev=False):
    shortname = instance.shortname if not is_prev else instance.prev_shortname
    folder = instance.folder
    sddir = SUBDOMAIN_DIR
    if is_josh(folder):
        sddir = JOSH_SUBDOMAIN_DIR
    sdconf = f"{sddir}/{shortname}.conf"
    if not is_josh(folder):
        sd_shorturl_related_conf = f"{SHORT_URL_DIR}/{shortname}.conf"
        if os.path.exists(sd_shorturl_related_conf):
            os.remove(sd_shorturl_related_conf)

    if os.path.exists(sdconf):
        os.remove(sdconf)


def create_subdomain_configuration(sender, instance, created,  **kwargs):
    if instance.approval_status is not APPROVED_STATUS or instance.folder.parent == None:
        return
    folder = instance.folder
    shortname = instance.shortname
    prev_shortname = instance.prev_shortname
    sddir = SUBDOMAIN_DIR
    if is_josh(folder):
        sddir = JOSH_SUBDOMAIN_DIR
    sdconf = f"{sddir}/{shortname}.conf"
    if prev_shortname:
        if not is_josh(folder):
            src = f"{SHORT_URL_DIR}/{prev_shortname}.conf"
            dest = f"{SHORT_URL_DIR}/{shortname}.conf"
            if os.path.exists(src):
                shutil.copy(src, dest)
        delete_configuration_util(instance, is_prev=True)

    if not os.path.exists(sddir):
        os.makedirs(sddir)
    f = open(sdconf, "w")

    configuration = ""
    domain_template = SUBDOMAIN_TEMPLATE if not is_josh(
        folder) else JOSH_SUBDOMAIN_TEMPLATE
    # Generate configuration
    template_handle = open(domain_template, "r")
    template = template_handle.read()
    t = Template(template=template)

    path = folder.relative_path
    pathArr = path.split("/")
    base_path = BASE_WEBSITE_PATH

    if is_josh(folder):
        base_path = JOSH_BASE_WEBSITE_PATH

    path = base_path + "/".join(pathArr[1:])

    try:
        homepage = instance.homepage.page.file.file_name if not is_josh(
            folder) else None
    except:
        homepage = 'index.html'

    configuration += t.substitute(
        short_name=shortname,
        path=path,
        certificate_file=CERTIFICATE_FILE,
        certificate_key=CERTIFICATE_KEY,
        certificate_chain=CERTIFICATE_CHAIN,
        home_page=homepage
    )
    f.write(configuration)
    f.close()


def delete_subdomain_configuration(sender, instance, **kwargs):
    if instance.approval_status != APPROVED_STATUS:
        return
    delete_configuration_util(instance)
