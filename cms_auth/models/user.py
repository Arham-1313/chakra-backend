from django.contrib.auth.models import AbstractUser
from django.db import models


class CMSUser(AbstractUser):
    """
    Model extending the base fields from AbstractUser 
    with additional fields for CMS admin and conf-admin 
    (special access to grant sub-domains to Josh Users)
    """
    is_cms_admin = models.BooleanField(default=False)
    is_conf_admin = models.BooleanField(default=False)
    display_picture = models.URLField(null=True)

    class Meta:
        app_label = "cms_auth"
