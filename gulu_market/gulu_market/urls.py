from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('', include('apps.market.urls', namespace='market')),
    path('accounts/', include('apps.accounts.urls', namespace='accounts')),
    path('accounts/', include('allauth.urls')),
    path('vendors/', include('apps.vendors.urls', namespace='vendors')),
    path('notifications/', include('apps.notifications.urls', namespace='notifications')),
    path('subscriptions/', include('apps.subscriptions.urls', namespace='subscriptions')),
    path('admin-panel/', include('apps.market.admin_urls', namespace='admin_panel')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

admin.site.site_header = "Gulu Main Market Admin"
admin.site.site_title = "Gulu Main Market"
admin.site.index_title = "Welcome to Gulu Main Market Administration"
