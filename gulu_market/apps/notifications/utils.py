from .models import Notification
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
import json


def send_notification(recipient, title, message, notif_type='system', sender=None, link=''):
    notif = Notification.objects.create(
        recipient=recipient,
        sender=sender,
        notification_type=notif_type,
        title=title,
        message=message,
        link=link,
    )
    # Push via WebSocket
    channel_layer = get_channel_layer()
    try:
        async_to_sync(channel_layer.group_send)(
            f'notifications_{recipient.id}',
            {
                'type': 'send_notification',
                'data': {
                    'id': notif.id,
                    'title': title,
                    'message': message,
                    'type': notif_type,
                    'link': link,
                }
            }
        )
    except Exception:
        pass
    return notif


def send_message_notification(vendor, customer, product):
    send_notification(
        recipient=vendor,
        sender=customer,
        title='New Message',
        message=f'{customer.username} sent you a message about "{product.title}"',
        notif_type='message',
        link=f'/market/inbox/',
    )


def send_product_posted_notification(product):
    # Notify category admin
    category = product.category
    if category.admin:
        send_notification(
            recipient=category.admin,
            sender=product.vendor,
            title='New Product Posted',
            message=f'{product.vendor.username} posted "{product.title}" in {category.name}',
            notif_type='product',
            link=f'/admin-panel/products/',
        )


def send_subscription_notification(vendor, plan):
    send_notification(
        recipient=vendor,
        title='Subscription Activated',
        message=f'Your {plan.name} subscription is now active!',
        notif_type='subscription',
        link='/subscriptions/my-subscription/',
    )


def send_review_notification(vendor, reviewer, product):
    send_notification(
        recipient=vendor,
        sender=reviewer,
        title='New Review',
        message=f'{reviewer.username} reviewed your product "{product.title}"',
        notif_type='review',
        link=f'/product/{product.slug}/',
    )
