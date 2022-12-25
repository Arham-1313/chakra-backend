from django.core.mail import send_mail


def _send_mail(subject, template, recipients_queryset):
    recipients_list = recipients_queryset.values_list(
        'email', flat=True).distinct()

    send_mail(subject=subject, message=template, from_email='from@yourdjangoapp.com',
              recipient_list=recipients_list, fail_silently=False)
