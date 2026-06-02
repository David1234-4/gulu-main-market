from django.contrib import admin
from .models import VendorProfile


@admin.register(VendorProfile)
class VendorProfileAdmin(admin.ModelAdmin):
    list_display = ('shop_name', 'user', 'is_verified', 'created_at')
    list_filter = ('is_verified',)
    search_fields = ('shop_name', 'user__username')
