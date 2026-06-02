from django import forms
from .models import Message, ProductReview, Product, Category


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ('subject', 'body')
        widgets = {
            'subject': forms.TextInput(attrs={'placeholder': 'Subject (optional)'}),
            'body': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Your message to the vendor...'}),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = ProductReview
        fields = ('rating', 'comment')
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Share your experience...'}),
        }


class ProductSearchForm(forms.Form):
    q = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'placeholder': 'Search products, vendors...',
        'class': 'search-input'
    }))
    category = forms.ModelChoiceField(
        queryset=Category.objects.filter(is_active=True),
        required=False,
        empty_label='All Categories'
    )
    min_price = forms.DecimalField(required=False, min_value=0, label='Min Price (UGX)')
    max_price = forms.DecimalField(required=False, min_value=0, label='Max Price (UGX)')
