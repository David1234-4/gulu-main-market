# Gulu Main Market 🛒

A full-featured Django marketplace for Gulu City, Uganda — with multi-admin roles, vendor shops, product listings, real-time notifications, WhatsApp integration, and MTN MoMo subscription payments.

---

## Features

- **Super Admin** — manages everything: categories, vendors, products, users, subscriptions
- **Category Admins** — assigned per category (e.g. Fruits Admin, Electronics Admin)
- **Vendors** — register, subscribe, set up a shop, post products with images, contacts & payment options
- **Customers** — browse, search, wishlist, message vendors, leave reviews
- **Real-time Notifications** — WebSocket (Django Channels) for vendors & customers
- **WhatsApp Integration** — direct WhatsApp links on every product
- **MTN MoMo Payments** — vendor subscription payments via MTN Mobile Money
- **Subscription Plans** — vendors pay to list products (Basic / Standard / Premium)

---

## Project Structure

```
gulu_market/
├── manage.py
├── requirements.txt
├── .env.example
├── gulu_market/               # Django project config
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   ├── wsgi.py
│   └── templates/             # All HTML templates
│       ├── base/base.html
│       ├── market/
│       ├── accounts/
│       ├── vendors/
│       ├── subscriptions/
│       ├── notifications/
│       └── admin_panel/
└── apps/
    ├── accounts/              # Custom user model + auth
    ├── market/                # Categories, products, search, inbox
    ├── vendors/               # Vendor profiles & shop management
    ├── notifications/         # WebSocket real-time notifications
    └── subscriptions/         # Plans & MTN MoMo payments
```

---

## Quick Setup

### 1. Clone / Extract the project
```bash
cd gulu_market
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment
```bash
cp .env.example .env
# Edit .env with your settings
```

### 5. Run migrations
```bash
python manage.py makemigrations accounts market vendors notifications subscriptions
python manage.py migrate
```

### 6. Create super admin
```bash
python manage.py shell
```
```python
from apps.accounts.models import CustomUser
u = CustomUser.objects.create_superuser('admin', 'admin@gulumainmarket.com', 'admin123')
u.role = 'super_admin'
u.save()
exit()
```

### 7. Add subscription plans (via Django admin or shell)
```bash
python manage.py shell
```
```python
from apps.subscriptions.models import SubscriptionPlan
SubscriptionPlan.objects.create(name='Basic', price=50000, duration_days=30, max_products=10, features=['Basic listing', 'WhatsApp contact'])
SubscriptionPlan.objects.create(name='Standard', price=100000, duration_days=30, max_products=30, is_featured=True, features=['Priority listing', 'WhatsApp & Email', 'Featured badge'])
SubscriptionPlan.objects.create(name='Premium', price=200000, duration_days=30, max_products=100, features=['Unlimited priority', 'All payment methods', 'Featured on homepage', 'Dedicated support'])
exit()
```

### 8. Add sample categories
```python
from apps.market.models import Category
Category.objects.create(name='Fresh Fruits', icon='', description='Fresh fruits from local farms')
Category.objects.create(name='Vegetables', icon='', description='Fresh vegetables daily')
Category.objects.create(name='Electronics', icon='', description='Phones, TVs, laptops and more')
Category.objects.create(name='Clothes & Fashion', icon='', description='Men, women and children clothing')
Category.objects.create(name='Household Items', icon='', description='Furniture, utensils, decor')
Category.objects.create(name='Shoes', icon='', description='All types of footwear')
Category.objects.create(name='Food & Snacks', icon='', description='Ready food, snacks and drinks')
Category.objects.create(name='Building Materials', icon='', description='Cement, iron sheets, tiles')
```

### 9. Collect static files
```bash
python manage.py collectstatic
```

### 10. Run the server
```bash
python manage.py runserver
```

Visit: **http://127.0.0.1:8000**
Admin panel: **http://127.0.0.1:8000/django-admin/**
Market admin: **http://127.0.0.1:8000/admin-panel/**

---

## User Roles

| Role | Access |
|------|--------|
| `super_admin` | Full access — categories, vendors, products, users, subscriptions |
| `category_admin` | Manages vendors/products in their assigned category |
| `vendor` | Posts products, manages shop, receives messages & notifications |
| `customer` | Browses, wishlists, messages vendors, leaves reviews |

---

## Key URLs

| URL | Description |
|-----|-------------|
| `/` | Homepage |
| `/categories/` | All categories |
| `/category/<slug>/` | Category products |
| `/product/<slug>/` | Product detail |
| `/search/` | Search products |
| `/vendors/` | All vendor shops |
| `/vendors/shop/<username>/` | Individual vendor shop |
| `/vendors/dashboard/` | Vendor dashboard |
| `/vendors/products/add/` | Add product |
| `/accounts/register/customer/` | Customer registration |
| `/accounts/register/vendor/` | Vendor registration |
| `/subscriptions/plans/` | Subscription plans |
| `/admin-panel/` | Market admin panel |
| `/notifications/` | Notifications list |
| `/market/inbox/` | Message inbox |

---

## WebSocket Notifications
Real-time notifications use Django Channels. For production, install Redis and update `.env`:
```
REDIS_URL=redis://localhost:6379/0
```
Then run with Daphne:
```bash
pip install daphne
daphne -p 8000 gulu_market.asgi:application
```

---

## Production Deployment
1. Set `DEBUG=False` in `.env`
2. Configure PostgreSQL database
3. Set up Redis for channels
4. Use Gunicorn + Nginx
5. Configure proper `ALLOWED_HOSTS`
6. Set up MTN MoMo production API keys

---

## Tech Stack
- **Backend**: Django 4.2, Django Channels (WebSockets)
- **Frontend**: Bootstrap 5, Google Fonts (Baloo 2 + Nunito)
- **Database**: SQLite (dev) / PostgreSQL (production)
- **Payments**: MTN MoMo API
- **Real-time**: Django Channels + Redis
- **Storage**: WhiteNoise (static), Pillow (images)

---

Built with ❤️ for Gulu, Uganda 🇺🇬
