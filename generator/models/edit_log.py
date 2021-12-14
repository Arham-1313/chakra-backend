from django.db import models
from cms_auth.utils.constants import ACTIONS
from cms_auth.models import Page, CMSUser


class EditLog(models.Model):
    """
    Model for recording the add,edit,delete logs of a user on a page
    """
    time = models.DateTimeField(auto_now=True)
    action = models.CharField(max_length=15, choices=ACTIONS)
    page = models.ForeignKey(
        Page, on_delete=models.CASCADE, related_name="page_logs")
    user = models.ForeignKey(
        CMSUser, on_delete=models.CASCADE, related_name="user_logs")

    class Meta:
        app_label = "generator"
