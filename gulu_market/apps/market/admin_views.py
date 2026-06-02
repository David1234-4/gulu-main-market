from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Sum
from django.utils.decorators import method_decorator
from .models import Category, Product, SubCategory
from apps.accounts.models import CustomUser
from apps.subscriptions.models import Subscription
from .forms_admin import CategoryForm, CategoryAdminForm


def super_admin_required(func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role not in ['super_admin']:
            messages.error(request, 'Access denied. Super admin required.')
            return redirect('market:home')
        return func(request, *args, **kwargs)
    return wrapper


def admin_required(func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or request.user.role not in ['super_admin', 'category_admin']:
            messages.error(request, 'Access denied. Admin required.')
            return redirect('market:home')
        return func(request, *args, **kwargs)
    return wrapper


@admin_required
def dashboard(request):
    total_products = Product.objects.filter(is_active=True).count()
    total_vendors = CustomUser.objects.filter(role='vendor').count()
    total_customers = CustomUser.objects.filter(role='customer').count()
    total_categories = Category.objects.filter(is_active=True).count()
    active_subscriptions = Subscription.objects.filter(is_active=True).count()
    recent_products = Product.objects.filter(is_active=True).order_by('-created_at')[:10]
    recent_vendors = CustomUser.objects.filter(role='vendor').order_by('-date_joined')[:10]

    context = {
        'total_products': total_products,
        'total_vendors': total_vendors,
        'total_customers': total_customers,
        'total_categories': total_categories,
        'active_subscriptions': active_subscriptions,
        'recent_products': recent_products,
        'recent_vendors': recent_vendors,
    }
    return render(request, 'admin_panel/dashboard.html', context)


@super_admin_required
def manage_categories(request):
    categories = Category.objects.all().annotate(product_count=Count('products'))
    return render(request, 'admin_panel/categories.html', {'categories': categories})


@super_admin_required
def add_category(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category added successfully!')
            return redirect('admin_panel:categories')
    else:
        form = CategoryForm()
    return render(request, 'admin_panel/category_form.html', {'form': form, 'title': 'Add Category'})


@super_admin_required
def edit_category(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated!')
            return redirect('admin_panel:categories')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'admin_panel/category_form.html', {'form': form, 'title': 'Edit Category'})


@super_admin_required
def delete_category(request, pk):
    category = get_object_or_404(Category, pk=pk)
    category.delete()
    messages.success(request, 'Category deleted.')
    return redirect('admin_panel:categories')


@admin_required
def manage_vendors(request):
    vendors = CustomUser.objects.filter(role='vendor').order_by('-date_joined')
    return render(request, 'admin_panel/vendors.html', {'vendors': vendors})


@super_admin_required
def approve_vendor(request, pk):
    vendor = get_object_or_404(CustomUser, pk=pk, role='vendor')
    vendor.is_verified = True
    vendor.save()
    messages.success(request, f'Vendor {vendor.username} approved!')
    return redirect('admin_panel:vendors')


@super_admin_required
def suspend_vendor(request, pk):
    vendor = get_object_or_404(CustomUser, pk=pk, role='vendor')
    vendor.is_active = False
    vendor.save()
    messages.success(request, f'Vendor {vendor.username} suspended.')
    return redirect('admin_panel:vendors')


@admin_required
def manage_products(request):
    if request.user.role == 'super_admin':
        products = Product.objects.all().order_by('-created_at')
    else:
        managed_cats = request.user.managed_categories.all()
        products = Product.objects.filter(category__in=managed_cats).order_by('-created_at')
    return render(request, 'admin_panel/products.html', {'products': products})


@admin_required
def toggle_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.is_active = not product.is_active
    product.save()
    status = 'activated' if product.is_active else 'deactivated'
    messages.success(request, f'Product {status}.')
    return redirect('admin_panel:products')


@super_admin_required
def feature_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.is_featured = not product.is_featured
    product.save()
    messages.success(request, f'Product {"featured" if product.is_featured else "unfeatured"}.')
    return redirect('admin_panel:products')


@super_admin_required
def manage_users(request):
    users = CustomUser.objects.all().order_by('-date_joined')
    return render(request, 'admin_panel/users.html', {'users': users})


@super_admin_required
def add_category_admin(request):
    if request.method == 'POST':
        form = CategoryAdminForm(request.POST)
        if form.is_valid():
            user = get_object_or_404(CustomUser, pk=form.cleaned_data['user_id'])
            user.role = 'category_admin'
            user.save()
            messages.success(request, f'{user.username} is now a category admin.')
            return redirect('admin_panel:users')
    else:
        form = CategoryAdminForm()
    return render(request, 'admin_panel/add_category_admin.html', {'form': form})


@super_admin_required
def manage_subscriptions(request):
    subscriptions = Subscription.objects.all().order_by('-started_at')
    return render(request, 'admin_panel/subscriptions.html', {'subscriptions': subscriptions})


@admin_required
def reports(request):
    from django.db.models.functions import TruncMonth
    products_by_category = Category.objects.annotate(count=Count('products')).order_by('-count')
    top_vendors = CustomUser.objects.filter(role='vendor').annotate(
        product_count=Count('products')
    ).order_by('-product_count')[:10]
    context = {
        'products_by_category': products_by_category,
        'top_vendors': top_vendors,
    }
    return render(request, 'admin_panel/reports.html', context)
