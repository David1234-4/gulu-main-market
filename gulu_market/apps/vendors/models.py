from django.db import models
from apps.accounts.models import CustomUser
from apps.market.models import Category


class VendorProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='vendor_profile')
    shop_name = models.CharField(max_length=200)
    shop_description = models.TextField(blank=True)
    shop_logo = models.ImageField(upload_to='shops/logos/', blank=True, null=True)
    shop_banner = models.ImageField(upload_to='shops/banners/', blank=True, null=True)
    categories = models.ManyToManyField(Category, blank=True)
    whatsapp = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    mtn_momo_number = models.CharField(max_length=20, blank=True)
    airtel_money_number = models.CharField(max_length=20, blank=True)
    accepts_cash = models.BooleanField(default=True)
    location_in_market = models.CharField(max_length=200, blank=True, help_text='E.g. Section A, Stall 12')
    facebook = models.URLField(blank=True)
    instagram = models.CharField(max_length=100, blank=True)
    total_sales = models.PositiveIntegerField(default=0)
    rating = models.FloatField(default=0.0)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.shop_name

    @property
    def product_count(self):
        return self.user.products.filter(is_active=True).count()
