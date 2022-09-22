import os
from string import Template
from confman.config import BASE_WEBSITE_PATH, DEPARTMENT_SUBDOMAIN_DIR, JOSH_SUBDOMAIN_DIR, SUBDOMAIN_TEMPLATE, CERTIFICATE_FILE, CERTIFICATE_KEY, CERTIFICATE_CHAIN, CONFIG_DIR
from generator.constants import JOSH_USER_FOLDER

# iitr.conf already has its short urls included, so that is not considered seperately in the template


def create_subdomain_configuration(sender, instance, **kwargs):
    folder = instance.folder
    shortname = instance.shortname
    config = CONFIG_DIR
    sddir = DEPARTMENT_SUBDOMAIN_DIR

    if folder.parent.folder_name == JOSH_USER_FOLDER:
        sddir = JOSH_SUBDOMAIN_DIR

    sdconf = f"{sddir}/{shortname}.conf"

    if not os.path.exists(config):
        os.makedirs(config)
    f = open(sdconf, "w")

    configuration = ""

    # Generate configuration
    template_handle = open(SUBDOMAIN_TEMPLATE, "r")
    template = template_handle.read()
    t = Template(template=template)

    path = BASE_WEBSITE_PATH + folder.relative_path
    sd = instance.shortname
    homepage = instance.homepage.file.file_name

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
    shortname = instance.shortname
    config = CONFIG_DIR
    sdconf = f"{config}/subdomain/{shortname}.conf"
    os.remove(sdconf)
