from django.core.mail import send_mail, EmailMessage
from django.conf import settings

class Utils:
    @staticmethod
    def send_email(subject, message, recipient_list):
        email= EmailMessage(
            subject,
            message,
            settings.EMAIL_FROM,
            recipient_list,
            fail_silently=False,
        )
        email.send()
        