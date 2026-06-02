from django import forms
from apps.market.models import Category


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ('name', 'description', 'icon', 'image', 'admin', 'is_active')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class CategoryAdminForm(forms.Form):
    user_id = forms.IntegerField(label='User ID to promote')
