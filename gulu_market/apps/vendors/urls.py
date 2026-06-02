from django.urls import path
from . import views

app_name = 'vendors'

urlpatterns = [
    path('', views.vendor_list, name='vendor_list'),
    path('dashboard/', views.vendor_dashboard, name='dashboard'),
    path('setup/', views.setup_shop, name='setup_shop'),
    path('products/', views.my_products, name='my_products'),
    path('products/add/', views.add_product, name='add_product'),
    path('products/<int:pk>/edit/', views.edit_product, name='edit_product'),
    path('products/<int:pk>/delete/', views.delete_product, name='delete_product'),
    path('shop/<str:username>/', views.vendor_shop, name='shop'),
]
