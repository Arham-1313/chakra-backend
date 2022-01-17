from django.db import models
from chakra_auth.models import ChakraUser
from chakra_auth.constants import ACTIONS
from generator.models import XMLPage


class EditLog(models.Model):
    """
    Model for recording the add and edit logs 
    of a user on a page
    """
    time = models.DateTimeField(auto_now=True)
    action = models.CharField(max_length=1, choices=ACTIONS)
    page = models.ForeignKey(
        XMLPage, on_delete=models.CASCADE, related_name="page_logs")
    user = models.ForeignKey(
        ChakraUser, on_delete=models.CASCADE, related_name="user_logs")

    class Meta:
        app_label = "generator"

    def __str__(self):
        return f"{self.id}:{self.action}|{self.page}"
