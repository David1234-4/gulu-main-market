from django import forms
from .models import VendorProfile
from apps.market.models import Product, ProductImage


class VendorProfileForm(forms.ModelForm):
    class Meta:
        model = VendorProfile
        fields = (
            'shop_name', 'shop_description', 'shop_logo', 'shop_banner',
            'categories', 'whatsapp', 'email', 'mtn_momo_number',
            'airtel_money_number', 'accepts_cash', 'location_in_market',
            'facebook', 'instagram'
        )
        widgets = {
            'shop_description': forms.Textarea(attrs={'rows': 4}),
            'categories': forms.CheckboxSelectMultiple(),
        }


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = (
            'title', 'category', 'subcategory', 'description', 'price',
            'negotiable', 'condition', 'quantity_available',
            'whatsapp_number', 'email_contact',
            'payment_mtn_momo', 'payment_cash', 'payment_airtel', 'payment_bank',
            'mtn_momo_number',
        )
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Describe your product in detail...'}),
            'title': forms.TextInput(attrs={'placeholder': 'Product title'}),
            'price': forms.NumberInput(attrs={'placeholder': 'Price in UGX'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['subcategory'].queryset = self.fields['subcategory'].queryset.none()
        if 'category' in self.data:
            try:
                from apps.market.models import SubCategory, Category
                category_id = int(self.data.get('category'))
                self.fields['subcategory'].queryset = SubCategory.objects.filter(category_id=category_id)
            except (ValueError, TypeError):
                pass
        elif self.instance.pk:
            self.fields['subcategory'].queryset = self.instance.category.subcategories.all()


class ProductImageForm(forms.ModelForm):
    class Meta:
        model = ProductImage
        fields = ('image', 'caption', 'is_primary')
