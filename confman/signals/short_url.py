import os
from string import Template

from celery import shared_task
from django.apps import apps
from django.db.models import Q

try:
    from confman.config import BASE_WEBSITE_PATH, CONFIG_DIR, SHORT_URL_DIR, SHORTURL_TEMPLATE
except ModuleNotFoundError:
    from confman.config_defaults import BASE_WEBSITE_PATH, CONFIG_DIR, SHORT_URL_DIR, SHORTURL_TEMPLATE
from confman.constants import APPROVED_STATUS, FACULTY_SHORT_URL
from confman.signals.subdomain import is_josh
from generator.constants import XML_FOLDER


def create_configuration(pages, subdomain):
    template_handle = open(SHORTURL_TEMPLATE, 'r')
    template = template_handle.read()
    t = Template(template=template)
    configuration = ''
    # Generate configuration
    for page in pages:
        path = page.page.file.relative_path
        pathArr = path.split('/')
        path = BASE_WEBSITE_PATH + '/'.join(pathArr[1:])

        valid_sus = page.shorturl.filter(approval_status=APPROVED_STATUS) & subdomain.subdomain_shorturls.all()
        for su in valid_sus:
            short_url = su.shorturl
            configuration += t.substitute(path=path, short_url=short_url)
            configuration += '\n'
    return configuration


def schedule_shorturlconf_create(sender, instance, **kwargs):
    if instance.url_type != FACULTY_SHORT_URL or instance.approval_status != APPROVED_STATUS:
        return
    if not os.path.exists(CONFIG_DIR):
        os.makedirs(CONFIG_DIR)
    if not os.path.exists(SHORT_URL_DIR):
        os.makedirs(SHORT_URL_DIR)
    create_shorturl_configuration.delay()


@shared_task
def create_shorturl_configuration():
    from generator.models import XMLPage

    Subdomain = apps.get_model('confman', 'Subdomain')
    subdomains = Subdomain.objects.all()
    configuration = ''
    pages = XMLPage.objects.exclude(Q(shorturl__isnull=True) | Q(file__isnull=True) | Q(page__isnull=True))
    for subdomain in subdomains:
        if subdomain.approval_status != APPROVED_STATUS:
            continue
        folder = subdomain.folder
        if is_josh(folder):
            continue
        filename = f'{SHORT_URL_DIR}/{subdomain.shortname}.conf'
        if folder.folder_name == XML_FOLDER:
            filename = f'{SHORT_URL_DIR}/iitr.conf'
        configuration = create_configuration(pages, subdomain)
        with open(filename, 'w') as f:
            f.write(configuration)
