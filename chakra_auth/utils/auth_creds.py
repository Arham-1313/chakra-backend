import os


def _setting(name, default=None):
    try:
        from django.conf import settings

        if settings.configured:
            return getattr(settings, name, default)
    except Exception:
        pass
    return os.getenv(name, default)


AUTH_TOKEN_URL = _setting('AUTH_TOKEN_URL')
AUTH_USER_DATA_URL = _setting('AUTH_USER_DATA_URL')
CLIENT_ID = _setting('CLIENT_ID')
REDIRECT_URI = _setting('OAUTH_REDIRECT_URI')
SECRET_TOKEN = _setting('SECRET_TOKEN')


GRANT_TYPE = 'authorization_code'
SCOPE = 'read'
