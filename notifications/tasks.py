import logging

from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings

from .models import LoginNotification

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_login_notification(self, notification_id):

    try:
        notification = LoginNotification.objects.get(
            id=notification_id
        )

        if notification.is_sent:
            return "Notification already sent"

        result = send_mail(
            subject="Login Notification",
            message=notification.message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[notification.email],
            fail_silently=False
        )

        if result == 1:
            notification.is_sent = True
            notification.save(update_fields=['is_sent'])
            return "Email sent successfully"

        raise Exception("Email sending failed")

    except LoginNotification.DoesNotExist:
        logger.error(
            "Notification %s does not exist",
            notification_id
        )
        return "Notification not found"

    except Exception as exc:
        logger.exception("Email sending failed")
        raise self.retry(exc=exc)
    