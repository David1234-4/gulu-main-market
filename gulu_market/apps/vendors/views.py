from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.forms import modelformset_factory
from .models import VendorProfile
from .forms import VendorProfileForm, ProductForm, ProductImageForm
from apps.market.models import Product, ProductImage
from apps.subscriptions.models import Subscription


def vendor_required(func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role != 'vendor':
            messages.error(request, 'Vendor account required.')
            return redirect('accounts:login')
        return func(request, *args, **kwargs)
    return wrapper


def has_active_subscription(user):
    return Subscription.objects.filter(vendor=user, is_active=True).exists()


@login_required
@vendor_required
def vendor_dashboard(request):
    try:
        profile = request.user.vendor_profile
    except VendorProfile.DoesNotExist:
        return redirect('vendors:setup_shop')

    subscription = Subscription.objects.filter(vendor=request.user, is_active=True).first()
    products = request.user.products.all().order_by('-created_at')
    active_products = products.filter(is_active=True).count()
    total_views = sum(p.views_count for p in products)

    context = {
        'profile': profile,
        'subscription': subscription,
        'products': products[:10],
        'active_products': active_products,
        'total_views': total_views,
        'total_products': products.count(),
    }
    return render(request, 'vendors/dashboard.html', context)


@login_required
@vendor_required
def setup_shop(request):
    try:
        profile = request.user.vendor_profile
    except VendorProfile.DoesNotExist:
        profile = None

    if request.method == 'POST':
        form = VendorProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            shop = form.save(commit=False)
            shop.user = request.user
            shop.save()
            form.save_m2m()
            messages.success(request, 'Shop profile saved!')
            return redirect('vendors:dashboard')
    else:
        form = VendorProfileForm(instance=profile)
    return render(request, 'vendors/setup_shop.html', {'form': form})


@login_required
@vendor_required
def add_product(request):
    if not has_active_subscription(request.user):
        messages.warning(request, 'You need an active subscription to add products.')
        return redirect('subscriptions:plans')

    ImageFormSet = modelformset_factory(ProductImage, form=ProductImageForm, extra=5, max_num=10)

    if request.method == 'POST':
        form = ProductForm(request.POST)
        formset = ImageFormSet(request.POST, request.FILES, queryset=ProductImage.objects.none())
        if form.is_valid() and formset.is_valid():
            product = form.save(commit=False)
            product.vendor = request.user
            product.save()
            for img_form in formset:
                if img_form.cleaned_data.get('image'):
                    img = img_form.save(commit=False)
                    img.product = product
                    img.save()
            # Notify category admin
            from apps.notifications.utils import send_product_posted_notification
            send_product_posted_notification(product)
            messages.success(request, f'Product "{product.title}" posted successfully!')
            return redirect('vendors:my_products')
    else:
        form = ProductForm()
        formset = ImageFormSet(queryset=ProductImage.objects.none())
    return render(request, 'vendors/add_product.html', {'form': form, 'formset': formset})


@login_required
@vendor_required
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk, vendor=request.user)
    ImageFormSet = modelformset_factory(ProductImage, form=ProductImageForm, extra=3)

    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        formset = ImageFormSet(request.POST, request.FILES, queryset=product.images.all())
        if form.is_valid() and formset.is_valid():
            form.save()
            for img_form in formset:
                if img_form.cleaned_data.get('image'):
                    img = img_form.save(commit=False)
                    img.product = product
                    img.save()
            messages.success(request, 'Product updated!')
            return redirect('vendors:my_products')
    else:
        form = ProductForm(instance=product)
        formset = ImageFormSet(queryset=product.images.all())
    return render(request, 'vendors/edit_product.html', {'form': form, 'formset': formset, 'product': product})


@login_required
@vendor_required
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk, vendor=request.user)
    product.delete()
    messages.success(request, 'Product deleted.')
    return redirect('vendors:my_products')


@login_required
@vendor_required
def my_products(request):
    products = request.user.products.all().order_by('-created_at')
    return render(request, 'vendors/my_products.html', {'products': products})


def vendor_shop(request, username):
    from apps.accounts.models import CustomUser
    vendor = get_object_or_404(CustomUser, username=username, role='vendor')
    try:
        profile = vendor.vendor_profile
    except VendorProfile.DoesNotExist:
        profile = None
    products = vendor.products.filter(is_active=True).order_by('-created_at')
    context = {'vendor': vendor, 'profile': profile, 'products': products}
    return render(request, 'vendors/shop.html', context)


def vendor_list(request):
    from apps.accounts.models import CustomUser
    vendors = CustomUser.objects.filter(role='vendor', is_active=True)
    return render(request, 'vendors/vendor_list.html', {'vendors': vendors})
