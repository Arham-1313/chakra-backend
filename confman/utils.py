from django.core.mail import send_mail
from celery import shared_task


@shared_task
def _send_mail(subject, template, recipients):
    send_mail(subject=subject, message=template, from_email='from@yourdjangoapp.com',
              recipient_list=recipients, fail_silently=False)
