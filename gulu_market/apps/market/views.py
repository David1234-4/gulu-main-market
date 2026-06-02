from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg
from django.core.paginator import Paginator
from django.http import JsonResponse
from .models import Category, Product, ProductReview, Message, Wishlist, Banner, SubCategory
from .forms import MessageForm, ReviewForm, ProductSearchForm


def home(request):
    categories = Category.objects.filter(is_active=True)[:12]
    featured_products = Product.objects.filter(is_active=True, is_featured=True)[:8]
    latest_products = Product.objects.filter(is_active=True)[:16]
    banners = Banner.objects.filter(is_active=True)[:5]
    context = {
        'categories': categories,
        'featured_products': featured_products,
        'latest_products': latest_products,
        'banners': banners,
    }
    return render(request, 'market/home.html', context)


def category_list(request):
    categories = Category.objects.filter(is_active=True)
    return render(request, 'market/category_list.html', {'categories': categories})


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    subcategories = category.subcategories.all()
    products = Product.objects.filter(category=category, is_active=True)

    subcategory_slug = request.GET.get('sub')
    if subcategory_slug:
        subcategory = get_object_or_404(SubCategory, slug=subcategory_slug, category=category)
        products = products.filter(subcategory=subcategory)

    sort = request.GET.get('sort', '-created_at')
    valid_sorts = ['-created_at', 'price', '-price', '-views_count']
    if sort in valid_sorts:
        products = products.order_by(sort)

    paginator = Paginator(products, 20)
    page = request.GET.get('page')
    products = paginator.get_page(page)

    context = {
        'category': category,
        'subcategories': subcategories,
        'products': products,
    }
    return render(request, 'market/category_detail.html', context)


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    product.views_count += 1
    product.save(update_fields=['views_count'])

    reviews = product.reviews.all()
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg']
    related_products = Product.objects.filter(
        category=product.category, is_active=True
    ).exclude(pk=product.pk)[:6]

    in_wishlist = False
    if request.user.is_authenticated:
        in_wishlist = Wishlist.objects.filter(user=request.user, product=product).exists()

    review_form = ReviewForm()
    message_form = MessageForm()

    if request.method == 'POST':
        if 'review_submit' in request.POST and request.user.is_authenticated:
            review_form = ReviewForm(request.POST)
            if review_form.is_valid():
                review = review_form.save(commit=False)
                review.product = product
                review.reviewer = request.user
                review.save()
                messages.success(request, 'Review submitted!')
                return redirect('market:product_detail', slug=slug)

        elif 'message_submit' in request.POST and request.user.is_authenticated:
            message_form = MessageForm(request.POST)
            if message_form.is_valid():
                msg = message_form.save(commit=False)
                msg.sender = request.user
                msg.recipient = product.vendor
                msg.product = product
                msg.save()
                # Send notification
                from apps.notifications.utils import send_message_notification
                send_message_notification(product.vendor, request.user, product)
                messages.success(request, 'Message sent to vendor!')
                return redirect('market:product_detail', slug=slug)

    context = {
        'product': product,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'related_products': related_products,
        'in_wishlist': in_wishlist,
        'review_form': review_form,
        'message_form': message_form,
    }
    return render(request, 'market/product_detail.html', context)


def search(request):
    form = ProductSearchForm(request.GET)
    products = Product.objects.filter(is_active=True)

    if form.is_valid():
        q = form.cleaned_data.get('q')
        category = form.cleaned_data.get('category')
        min_price = form.cleaned_data.get('min_price')
        max_price = form.cleaned_data.get('max_price')

        if q:
            products = products.filter(
                Q(title__icontains=q) |
                Q(description__icontains=q) |
                Q(vendor__username__icontains=q)
            )
        if category:
            products = products.filter(category=category)
        if min_price:
            products = products.filter(price__gte=min_price)
        if max_price:
            products = products.filter(price__lte=max_price)

    paginator = Paginator(products, 20)
    page = request.GET.get('page')
    products = paginator.get_page(page)

    return render(request, 'market/search.html', {'products': products, 'form': form})


@login_required
def toggle_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist_item, created = Wishlist.objects.get_or_create(user=request.user, product=product)
    if not created:
        wishlist_item.delete()
        return JsonResponse({'status': 'removed'})
    return JsonResponse({'status': 'added'})


@login_required
def wishlist(request):
    items = Wishlist.objects.filter(user=request.user).select_related('product')
    return render(request, 'market/wishlist.html', {'items': items})


@login_required
def inbox(request):
    received = Message.objects.filter(recipient=request.user)
    sent = Message.objects.filter(sender=request.user)
    # Mark all received as read
    received.filter(is_read=False).update(is_read=True)
    return render(request, 'market/inbox.html', {'received': received, 'sent': sent})
