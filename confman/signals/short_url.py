import os
from string import Template
from confman.constants import APPROVED_STATUS, FACULTY_SHORT_URL
from generator.constants import XML_FOLDER

from confman.config import CONFIG_DIR, DEPARTMENT_SHORT_URL_DIR, SHORTURL_TEMPLATE
from django.db.models import Q


def create_configuration(pages):
    template_handle = open(SHORTURL_TEMPLATE, "r")
    template = template_handle.read()
    t = Template(template=template)
    configuration = ""
    # Generate configuration
    for page in pages:
        path = page.file.path
        for su in page.shorturl.all():
            short_url = su.shorturl
            configuration += t.substitute(path=path, short_url=short_url)
            configuration += '\n'
    return configuration


def get_subdomain_valid_pages(pages, parent_folder):
    sd_pages = set()
    for page in pages:
        folder = page.get_folder
        while folder != None:
            if folder == parent_folder:
                sd_pages.add(page)
                break
            folder = folder.parent
    return sd_pages


def create_shorturl_configuration(sender, instance, **kwargs):
    from generator.models import XMLPage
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
        subdomain_pages = get_subdomain_valid_pages(pages, folder)
        configuration = create_configuration(subdomain_pages)
        with open(filename, "w") as f:
            f.write(configuration)
