import os
from string import Template

from confman.models import Subdomain
from confman.config import SUBDOMAIN_TEMPLATE, CERTIFICATE_FILE, CERTIFICATE_KEY, CERTIFICATE_CHAIN, CONFIG_DIR


def create_subdomain_configuration():
    config = CONFIG_DIR
    sdconf = f"{config}/subdomain.conf"
    if not os.path.exists(config):
        os.makedirs(config)

    f = open(sdconf, "w")

    configuration = ""
    subdomains = Subdomain.objects.filter(isApproved=True)

    # Generate configuration
    template_handle = open(SUBDOMAIN_TEMPLATE, "r")
    template = template_handle.read()
    t = Template(template=template)
    for subdomain in subdomains:
        path = subdomain.directory_path
        sd = subdomain.subdomain

        configuration += t.substitute(
            path=path,
            sd=sd,
            certificate_file=CERTIFICATE_FILE,
            certificate_key=CERTIFICATE_KEY,
            certificate_chain=CERTIFICATE_CHAIN
        )

    f.write(configuration)
    f.close()
