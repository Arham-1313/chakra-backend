from celery import shared_task
from django.core.mail import send_mail
from django.utils.html import strip_tags

from chakra_backend.settings import EMAIL_HOST_USER


@shared_task
def _send_mail(subject, template, recipients):
    text_content = strip_tags(template)
    html_content = template
    from_email = EMAIL_HOST_USER
    send_mail(
        subject=subject,
        message=text_content,
        from_email=from_email,
        recipient_list=recipients,
        html_message=html_content,
    )
