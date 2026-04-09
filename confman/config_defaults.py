import os
from pathlib import Path


def _configured_base_dir():
    try:
        from django.conf import settings

        if settings.configured:
            return Path(settings.BASE_DIR)
    except Exception:
        pass
    return Path(__file__).resolve().parent.parent


def _configured_personal_root(base_dir):
    try:
        from django.conf import settings

        if settings.configured and getattr(settings, 'PERSONAL_ROOT', None):
            return Path(settings.PERSONAL_ROOT)
    except Exception:
        pass
    return base_dir / 'website'


def _with_trailing_slash(path_value):
    path = str(path_value)
    return path if path.endswith('/') else f'{path}/'


BASE_DIR = _configured_base_dir()
PERSONAL_ROOT = _configured_personal_root(BASE_DIR)
CONFIG_DIR = os.getenv('CONFMAN_CONFIG_DIR', str(BASE_DIR / 'reverse_proxy_configurations'))

CERTIFICATE_FILE = os.getenv('CONFMAN_CERTIFICATE_FILE', '')
CERTIFICATE_KEY = os.getenv('CONFMAN_CERTIFICATE_KEY', '')
CERTIFICATE_CHAIN = os.getenv('CONFMAN_CERTIFICATE_CHAIN', '')

SUBDOMAIN_TEMPLATE = os.getenv(
    'CONFMAN_SUBDOMAIN_TEMPLATE',
    str(BASE_DIR / 'confman' / 'config_makers' / 'subdomain_template.txt'),
)
SHORTURL_TEMPLATE = os.getenv(
    'CONFMAN_SHORTURL_TEMPLATE',
    str(BASE_DIR / 'confman' / 'config_makers' / 'shorturl_template.txt'),
)
JOSHURL_TEMPLATE = os.getenv(
    'CONFMAN_JOSHURL_TEMPLATE',
    str(BASE_DIR / 'confman' / 'config_makers' / 'joshurl_template.txt'),
)
JOSH_SUBDOMAIN_TEMPLATE = os.getenv(
    'CONFMAN_JOSH_SUBDOMAIN_TEMPLATE',
    str(BASE_DIR / 'confman' / 'config_makers' / 'josh-subdomain_template.txt'),
)

BASE_WEBSITE_PATH = _with_trailing_slash(os.getenv('CONFMAN_BASE_WEBSITE_PATH', str(PERSONAL_ROOT)))
JOSH_BASE_WEBSITE_PATH = _with_trailing_slash(os.getenv('CONFMAN_JOSH_BASE_WEBSITE_PATH', str(PERSONAL_ROOT)))
SHORT_URL_DIR = os.path.join(CONFIG_DIR, 'shorturls')
SUBDOMAIN_DIR = os.path.join(CONFIG_DIR, 'subdomains')
JOSH_SUBDOMAIN_DIR = os.path.join(CONFIG_DIR, 'josh-subdomains')
