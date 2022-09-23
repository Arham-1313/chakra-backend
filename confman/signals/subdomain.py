import os
from string import Template
from confman.config import BASE_WEBSITE_PATH, DEPARTMENT_SUBDOMAIN_DIR, JOSH_SUBDOMAIN_DIR, JOSH_SUBDOMAIN_TEMPLATE, SUBDOMAIN_TEMPLATE, CERTIFICATE_FILE, CERTIFICATE_KEY, CERTIFICATE_CHAIN, CONFIG_DIR
from confman.constants import APPROVED_STATUS
from generator.constants import JOSH_USER_FOLDER
from django.dispatch import receiver
from django.db.models.signals import post_save, pre_delete
from confman.models import Subdomain
# iitr.conf already has its short urls included, so that is not considered seperately in the template


@receiver(post_save, sender=Subdomain)
def create_subdomain_configuration(sender, instance, created,  **kwargs):
    print("I am triggered", created)
    if instance.approval_status is not APPROVED_STATUS:
        return
    folder = instance.folder
    shortname = instance.shortname
    config = CONFIG_DIR
    sddir = DEPARTMENT_SUBDOMAIN_DIR
    is_josh = (folder.parent.folder_name == JOSH_USER_FOLDER)
    if is_josh:
        sddir = JOSH_SUBDOMAIN_DIR

    sdconf = f"{sddir}/{shortname}.conf"

    if not os.path.exists(config):
        os.makedirs(config)
    f = open(sdconf, "w")

    configuration = ""
    domain_template = SUBDOMAIN_TEMPLATE if not is_josh else JOSH_SUBDOMAIN_TEMPLATE
    # Generate configuration
    template_handle = open(domain_template, "r")
    template = template_handle.read()
    t = Template(template=template)

    path = BASE_WEBSITE_PATH + folder.relative_path
    homepage = instance.homepage.page.file.file_name if not is_josh else None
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


@receiver(pre_delete, sender=Subdomain)
def delete_subdomain_configuration(sender, instance, **kwargs):
    shortname = instance.shortname
    folder = instance.folder
    sddir = DEPARTMENT_SUBDOMAIN_DIR
    is_josh = (folder.parent.folder_name == JOSH_USER_FOLDER)
    if is_josh:
        sddir = JOSH_SUBDOMAIN_DIR
    sdconf = f"{sddir}/{shortname}.conf"
    os.remove(sdconf)
