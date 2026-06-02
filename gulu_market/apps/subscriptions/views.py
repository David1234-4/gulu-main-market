from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
import uuid
from .models import SubscriptionPlan, Subscription, PaymentTransaction


@login_required
def plans(request):
    plans = SubscriptionPlan.objects.filter(is_active=True)
    current = Subscription.objects.filter(vendor=request.user, is_active=True).first()
    return render(request, 'subscriptions/plans.html', {'plans': plans, 'current': current})


@login_required
def subscribe(request, plan_id):
    plan = get_object_or_404(SubscriptionPlan, pk=plan_id, is_active=True)
    if request.user.role != 'vendor':
        messages.error(request, 'Only vendors can subscribe.')
        return redirect('market:home')

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method', 'mtn_momo')
        phone_number = request.POST.get('phone_number', '')

        # Create subscription record
        subscription = Subscription.objects.create(
            vendor=request.user,
            plan=plan,
            payment_method=payment_method,
            amount_paid=plan.price,
            status='pending'
        )

        # Create payment transaction
        reference = str(uuid.uuid4())[:8].upper()
        PaymentTransaction.objects.create(
            subscription=subscription,
            amount=plan.price,
            method=payment_method,
            reference=reference,
            phone_number=phone_number,
        )

        # In production: integrate with MTN MoMo API here
        # For demo, auto-activate
        subscription.activate()
        messages.success(request, f'Subscription activated! Reference: {reference}')

        from apps.notifications.utils import send_subscription_notification
        send_subscription_notification(request.user, plan)

        return redirect('vendors:dashboard')

    return render(request, 'subscriptions/subscribe.html', {'plan': plan})


@login_required
def my_subscription(request):
    subscriptions = Subscription.objects.filter(vendor=request.user).order_by('-created_at')
    for sub in subscriptions:
        sub.check_and_update_status()
    current = subscriptions.filter(is_active=True).first()
    return render(request, 'subscriptions/my_subscription.html', {
        'subscriptions': subscriptions,
        'current': current
    })
