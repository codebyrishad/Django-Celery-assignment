from django.db import models
from django.contrib.auth.models import User
# Create your models here.
class LoginNotification(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='login_notifications'
    )

    email = models.EmailField()

    message = models.TextField()

    scheduled_at = models.DateTimeField()

    is_sent = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.email}"