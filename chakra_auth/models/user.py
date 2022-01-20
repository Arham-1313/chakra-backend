from django.contrib.auth.models import AbstractUser
from django.db import models


class ChakraUser(AbstractUser):
    """
    Model extending the base fields from AbstractUser 
    with additional fields for Chakra admin and conf-admin 
    (special access to grant sub-domains to Josh Users)
    """
    full_name = models.CharField(max_length=100, blank=True)
    is_chakra_admin = models.BooleanField(default=False)
    is_conf_admin = models.BooleanField(default=False)
    display_picture = models.URLField(null=True)

    class Meta:
        app_label = "chakra_auth"

    def __str__(self) -> str:
        return f"{self.full_name}, {self.email}"
