from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from axes.admin import AxesAdmin
from axes.models import AccessLog
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'is_verified', 'date_joined')
    list_filter = ('role', 'is_verified', 'is_active')
    search_fields = ('username', 'email', 'phone')
    fieldsets = UserAdmin.fieldsets + (
        ('Market Info', {'fields': ('role', 'phone', 'profile_picture', 'bio', 'location', 'is_verified')}),
    )
