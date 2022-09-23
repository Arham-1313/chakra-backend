import os
from string import Template
from confman.constants import APPROVED_STATUS, FACULTY_SHORT_URL
from confman.models import Shorturl
from generator.constants import XML_FOLDER

from generator.models import XMLPage
from confman.config import CONFIG_DIR, DEPARTMENT_SHORT_URL_DIR, SHORTURL_TEMPLATE
from django.dispatch import receiver
from django.db.models.signals import post_save
from django.db.models import Q


def create_configuration(pages):
    template_handle = open(SHORTURL_TEMPLATE, "r")
    template = template_handle.read()
    t = Template(template=template)

    # Generate configuration
    for page in pages:
        path = page.file.path
        short_url = page.short_url

        configuration += t.substitute(path=path, short_url=short_url)

    return configuration


@receiver(post_save, sender=Shorturl)
def create_shorturl_configuration(sender, instance, **kwargs):
    if instance.url_type != FACULTY_SHORT_URL or instance.approval_status != APPROVED_STATUS:
        return
    config = CONFIG_DIR
    if not os.path.exists(config):
        os.makedirs(config)
    if not os.path.exists(DEPARTMENT_SHORT_URL_DIR):
        os.makedirs(DEPARTMENT_SHORT_URL_DIR)

    subdomains = instance.subdomains.all()
    configuration = ""
    pages = XMLPage.objects.exclude(
        Q(shorturl__isnull=True) | Q(file__isnull=True))

    for subdomain in subdomains:
        if subdomain.approval_status != APPROVED_STATUS:
            continue
        folder = subdomain.folder
        filename = f"{DEPARTMENT_SHORT_URL_DIR}/{subdomain.shortname}.conf"
        if folder.folder_name == XML_FOLDER:
            filename = f"{config}/faculty-shorturl.conf"
        subdomain_pages = pages.filter(file__folder=folder)
        configuration = create_configuration(subdomain_pages)
        with open(filename, "w") as f:
            f.write(configuration)
