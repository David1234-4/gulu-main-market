from django.db import models
from apps.accounts.models import CustomUser


class Notification(models.Model):
    TYPES = [
        ('message', 'New Message'),
        ('product', 'Product Posted'),
        ('subscription', 'Subscription Update'),
        ('review', 'New Review'),
        ('system', 'System Notification'),
        ('order', 'Order Update'),
    ]
    recipient = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='app_notifications')
    sender = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='sent_notifications')
    notification_type = models.CharField(max_length=20, choices=TYPES, default='system')
    title = models.CharField(max_length=200)
    message = models.TextField()
    link = models.CharField(max_length=500, blank=True,null=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification for {self.recipient.username}: {self.title}"
