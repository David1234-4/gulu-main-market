from django.urls import path
from . import admin_views

app_name = 'admin_panel'

urlpatterns = [
    path('', admin_views.dashboard, name='dashboard'),
    path('categories/', admin_views.manage_categories, name='categories'),
    path('categories/add/', admin_views.add_category, name='add_category'),
    path('categories/<int:pk>/edit/', admin_views.edit_category, name='edit_category'),
    path('categories/<int:pk>/delete/', admin_views.delete_category, name='delete_category'),
    path('vendors/', admin_views.manage_vendors, name='vendors'),
    path('vendors/<int:pk>/approve/', admin_views.approve_vendor, name='approve_vendor'),
    path('vendors/<int:pk>/suspend/', admin_views.suspend_vendor, name='suspend_vendor'),
    path('products/', admin_views.manage_products, name='products'),
    path('products/<int:pk>/toggle/', admin_views.toggle_product, name='toggle_product'),
    path('products/<int:pk>/feature/', admin_views.feature_product, name='feature_product'),
    path('users/', admin_views.manage_users, name='users'),
    path('users/add-category-admin/', admin_views.add_category_admin, name='add_category_admin'),
    path('subscriptions/', admin_views.manage_subscriptions, name='subscriptions'),
    path('reports/', admin_views.reports, name='reports'),
]
