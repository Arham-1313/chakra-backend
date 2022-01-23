from os import environ
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration


def initialize_sentry(dsn: str = None):
    """
    An initializer function for sentry
    :param dsn
    """
    if dsn is not None:
        sentry_sdk.init(
            dsn=dsn,
            integrations=[
                DjangoIntegration()
            ],
        )
