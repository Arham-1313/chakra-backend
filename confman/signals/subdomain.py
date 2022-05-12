import os
from string import Template

from confman.config import SUBDOMAIN_TEMPLATE, CERTIFICATE_FILE, CERTIFICATE_KEY, CERTIFICATE_CHAIN, CONFIG_DIR


def create_subdomain_configuration(sender, instance, **kwargs):
    Folder = apps.get_model('filemanager.folder')
    Subdomain = apps.get_model('confman.subdomain')

    folder = instance.folder
    shortname = instance.shortname
    config = CONFIG_DIR

    sdconf = f"{config}/subdomain/{shortname}_subdomain.conf"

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
    sdconf = f"{config}/subdomain/{shortname}_subdomain.conf"
    os.remove(sdconf)
