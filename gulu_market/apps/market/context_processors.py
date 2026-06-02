from .models import Category, Message


def market_context(request):
    categories = Category.objects.filter(is_active=True)[:15]
    unread_count = 0
    if request.user.is_authenticated:
        unread_count = Message.objects.filter(recipient=request.user, is_read=False).count()
    return {
        'nav_categories': categories,
        'unread_messages_count': unread_count,
    }
