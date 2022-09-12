import os
from string import Template

from generator.models import XMLPage
from confman.config import CONFIG_DIR, SHORTURL_TEMPLATE


def create_shorturl_configuration():
    config = CONFIG_DIR
    short_url_conf = f"{config}/short-url.conf"
    if not os.path.exists(config):
        os.makedirs(config)

    f = open(short_url_conf, "w")

    configuration = ""
    pages = XMLPage.objects.exclude(shorturl__isnull=True)

    template_handle = open(SHORTURL_TEMPLATE, "r")
    template = template_handle.read()
    t = Template(template=template)

    # Generate configuration
    for page in pages:
        path = page.file.path
        short_url = page.short_url

        configuration += t.substitute(path=path, short_url=short_url)

    f.write(configuration)
    f.close()
