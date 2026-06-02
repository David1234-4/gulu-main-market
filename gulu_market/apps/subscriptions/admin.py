from django.contrib import admin
from .models import SubscriptionPlan, Subscription, PaymentTransaction


@admin.register(SubscriptionPlan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'duration_days', 'max_products', 'is_active', 'is_featured')


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ('vendor', 'plan', 'status', 'is_active', 'started_at', 'expires_at')
    list_filter = ('status', 'is_active')


@admin.register(PaymentTransaction)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('reference', 'amount', 'method', 'status', 'created_at')
