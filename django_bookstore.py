"""
Django Bookstore Project - Complete Implementation
Equivalent to the MERN bookstore project

SETUP:
1. django-admin startproject bookstore_project
2. cd bookstore_project
3. python manage.py startapp bookstore
4. pip install django pillow django-crispy-forms crispy-bootstrap5
5. Copy code to respective files
6. python manage.py makemigrations
7. python manage.py migrate
8. python manage.py load_sample_data
9. python manage.py runserver
"""

# ============================================================================
# MODELS (bookstore/models.py)
# ============================================================================
"""
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.hashers import make_password
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal

class User(AbstractUser):
    email = models.EmailField(unique=True)
    is_admin = models.BooleanField(default=False)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    def save(self, *args, **kwargs):
        if not self.pk:
            self.password = make_password(self.password)
        super().save(*args, **kwargs)

class Book(models.Model):
    CATEGORY_CHOICES = [
        ('Fiction', 'Fiction'), ('Non-Fiction', 'Non-Fiction'),
        ('Self-Help', 'Self-Help'), ('Biography', 'Biography'),
        ('Science', 'Science'), ('Technology', 'Technology'),
    ]
    
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    image = models.URLField(default="https://via.placeholder.com/300x400?text=Book")
    stock = models.IntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title

class OrderItem(models.Model):
    order = models.ForeignKey('Order', on_delete=models.CASCADE, related_name='items')
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField(default=1)

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'), ('processing', 'Processing'),
        ('shipped', 'Shipped'), ('delivered', 'Delivered'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    address = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Order {self.id} by {self.user.email}"
"""

# ============================================================================
# VIEWS (bookstore/views.py)
# ============================================================================
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q
from django.views.decorators.csrf import csrf_exempt
import json

from .models import User, Book, Order, OrderItem
from .forms import UserRegistrationForm, UserLoginForm, BookForm, OrderForm

def is_admin(user):
    return user.is_authenticated and user.is_admin

# Authentication Views
def register_view(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.username = form.cleaned_data['email']
            user.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('home')
    else:
        form = UserRegistrationForm()
    return render(request, 'bookstore/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, 'Login successful!')
                return redirect('home')
            else:
                messages.error(request, 'Invalid credentials')
    else:
        form = UserLoginForm()
    return render(request, 'bookstore/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.success(request, 'Logged out successfully')
    return redirect('home')

# Book Views
def home_view(request):
    books = Book.objects.all()
    featured_books = books[:4]
    recommended_books = books[4:8] if books.count() > 4 else books[2:6]
    context = {
        'featured_books': featured_books,
        'recommended_books': recommended_books,
    }
    return render(request, 'bookstore/home.html', context)

def books_view(request):
    books = Book.objects.all()
    search_query = request.GET.get('search', '')
    category_filter = request.GET.get('category', '')
    
    if search_query:
        books = books.filter(
            Q(title__icontains=search_query) | 
            Q(author__icontains=search_query)
        )
    
    if category_filter:
        books = books.filter(category=category_filter)
    
    paginator = Paginator(books, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    categories = Book.objects.values_list('category', flat=True).distinct()
    
    context = {
        'books': page_obj,
        'categories': categories,
        'search_query': search_query,
        'category_filter': category_filter,
    }
    return render(request, 'bookstore/books.html', context)

def book_detail_view(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    return render(request, 'bookstore/book_detail.html', {'book': book})

# Admin Views
@login_required
@user_passes_test(is_admin)
def add_book_view(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Book added successfully!')
            return redirect('books')
    else:
        form = BookForm()
    return render(request, 'bookstore/add_book.html', {'form': form})

@login_required
@user_passes_test(is_admin)
def edit_book_view(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, 'Book updated successfully!')
            return redirect('book_detail', book_id=book.id)
    else:
        form = BookForm(instance=book)
    return render(request, 'bookstore/edit_book.html', {'form': form, 'book': book})

# Cart and Order Views
@login_required
def cart_view(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0
    
    for book_id, quantity in cart.items():
        try:
            book = Book.objects.get(id=book_id)
            item_total = book.price * quantity
            cart_items.append({
                'book': book,
                'quantity': quantity,
                'total': item_total
            })
            total += item_total
        except Book.DoesNotExist:
            continue
    
    return render(request, 'bookstore/cart.html', {
        'cart_items': cart_items,
        'total': total,
    })

@login_required
def add_to_cart_view(request, book_id):
    if request.method == 'POST':
        book = get_object_or_404(Book, id=book_id)
        cart = request.session.get('cart', {})
        
        if str(book_id) in cart:
            cart[str(book_id)] += 1
        else:
            cart[str(book_id)] = 1
        
        request.session['cart'] = cart
        request.session.modified = True
        messages.success(request, f'{book.title} added to cart!')
    
    return redirect('book_detail', book_id=book_id)

@login_required
def checkout_view(request):
    cart = request.session.get('cart', {})
    if not cart:
        messages.warning(request, 'Your cart is empty!')
        return redirect('books')
    
    cart_items = []
    total = 0
    
    for book_id, quantity in cart.items():
        try:
            book = Book.objects.get(id=book_id)
            item_total = book.price * quantity
            cart_items.append({
                'book': book,
                'quantity': quantity,
                'total': item_total
            })
            total += item_total
        except Book.DoesNotExist:
            continue
    
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.total = total
            order.save()
            
            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    book=item['book'],
                    title=item['book'].title,
                    price=item['book'].price,
                    quantity=item['quantity']
                )
            
            request.session['cart'] = {}
            request.session.modified = True
            messages.success(request, 'Order placed successfully!')
            return redirect('orders')
    else:
        form = OrderForm()
    
    return render(request, 'bookstore/checkout.html', {
        'cart_items': cart_items,
        'total': total,
        'form': form,
    })

@login_required
def orders_view(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'bookstore/orders.html', {'orders': orders})

# API Views
@csrf_exempt
def api_add_to_cart(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)
    
    try:
        data = json.loads(request.body)
        book_id = data.get('book_id')
        book = get_object_or_404(Book, id=book_id)
        
        cart = request.session.get('cart', {})
        if str(book_id) in cart:
            cart[str(book_id)] += 1
        else:
            cart[str(book_id)] = 1
        
        request.session['cart'] = cart
        request.session.modified = True
        
        return JsonResponse({'success': True, 'message': f'{book.title} added to cart!'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
"""

# ============================================================================
# FORMS (bookstore/forms.py)
# ============================================================================
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Book, Order

class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    name = forms.CharField(max_length=100, required=True)
    
    class Meta:
        model = User
        fields = ('name', 'email', 'password1', 'password2')

class UserLoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'author', 'description', 'price', 'category', 'image', 'stock', 'rating']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'price': forms.NumberInput(attrs={'step': '0.01'}),
        }

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['address']
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Enter your shipping address'}),
        }
"""

# ============================================================================
# URLS (bookstore/urls.py)
# ============================================================================
"""
from django.urls import path
from . import views

app_name = 'bookstore'

urlpatterns = [
    # Authentication
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Books
    path('', views.home_view, name='home'),
    path('books/', views.books_view, name='books'),
    path('books/<int:book_id>/', views.book_detail_view, name='book_detail'),
    
    # Admin
    path('admin/books/add/', views.add_book_view, name='add_book'),
    path('admin/books/<int:book_id>/edit/', views.edit_book_view, name='edit_book'),
    
    # Cart
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:book_id>/', views.add_to_cart_view, name='add_to_cart'),
    
    # Orders
    path('checkout/', views.checkout_view, name='checkout'),
    path('orders/', views.orders_view, name='orders'),
    
    # API
    path('api/cart/add/', views.api_add_to_cart, name='api_add_to_cart'),
]
"""

# ============================================================================
# ADMIN (bookstore/admin.py)
# ============================================================================
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Book, Order, OrderItem

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'username', 'first_name', 'last_name', 'is_admin', 'is_staff')
    list_filter = ('is_admin', 'is_staff', 'is_active')
    search_fields = ('email', 'username', 'first_name', 'last_name')
    
    fieldsets = UserAdmin.fieldsets + (
        ('Custom Fields', {'fields': ('is_admin',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Custom Fields', {'fields': ('is_admin',)}),
    )

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'price', 'stock', 'rating', 'created_at')
    list_filter = ('category', 'created_at')
    search_fields = ('title', 'author', 'description')
    ordering = ('-created_at',)

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('title', 'price')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('user__email', 'user__username')
    ordering = ('-created_at',)
    inlines = [OrderItemInline]
"""

# ============================================================================
# SETTINGS (bookstore_project/settings.py)
# ============================================================================
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'your-secret-key-here'

DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'crispy_forms',
    'crispy_bootstrap5',
    'bookstore',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'bookstore_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'bookstore_project.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_USER_MODEL = 'bookstore.User'

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"

LOGIN_URL = '/login/'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/'
"""

# ============================================================================
# SAMPLE DATA COMMAND (bookstore/management/commands/load_sample_data.py)
# ============================================================================
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from bookstore.models import Book
from decimal import Decimal

User = get_user_model()

class Command(BaseCommand):
    help = 'Load sample data for the bookstore'

    def handle(self, *args, **options):
        # Create admin user
        admin_user, created = User.objects.get_or_create(
            email='admin@bookstore.com',
            defaults={
                'username': 'admin@bookstore.com',
                'first_name': 'Admin',
                'last_name': 'User',
                'is_admin': True,
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('Admin user created'))

        # Create regular user
        regular_user, created = User.objects.get_or_create(
            email='john@example.com',
            defaults={
                'username': 'john@example.com',
                'first_name': 'John',
                'last_name': 'Doe',
            }
        )
        if created:
            regular_user.set_password('password123')
            regular_user.save()
            self.stdout.write(self.style.SUCCESS('Regular user created'))

        # Sample books data
        books_data = [
            {
                'title': 'The Midnight Library',
                'author': 'Matt Haig',
                'description': 'Between life and death there is a library, and within that library, the shelves go on forever.',
                'price': Decimal('24.99'),
                'category': 'Fiction',
                'image': 'https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=300&h=400&fit=crop',
                'stock': 15,
                'rating': Decimal('4.5'),
            },
            {
                'title': 'Atomic Habits',
                'author': 'James Clear',
                'description': 'An Easy & Proven Way to Build Good Habits & Break Bad Ones.',
                'price': Decimal('19.99'),
                'category': 'Self-Help',
                'image': 'https://images.unsplash.com/photo-1589829085413-56de8ae18c73?w=300&h=400&fit=crop',
                'stock': 25,
                'rating': Decimal('4.8'),
            },
            {
                'title': 'The Seven Husbands of Evelyn Hugo',
                'author': 'Taylor Jenkins Reid',
                'description': 'A reclusive Hollywood icon finally tells her story.',
                'price': Decimal('22.99'),
                'category': 'Fiction',
                'image': 'https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=300&h=400&fit=crop',
                'stock': 12,
                'rating': Decimal('4.7'),
            },
            {
                'title': 'Educated',
                'author': 'Tara Westover',
                'description': 'A memoir about education and family.',
                'price': Decimal('21.99'),
                'category': 'Biography',
                'image': 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=300&h=400&fit=crop',
                'stock': 18,
                'rating': Decimal('4.6'),
            },
        ]

        # Create books
        for book_data in books_data:
            book, created = Book.objects.get_or_create(
                title=book_data['title'],
                author=book_data['author'],
                defaults=book_data
            )
            if created:
                self.stdout.write(f"Book '{book.title}' created")

        self.stdout.write(self.style.SUCCESS('Sample data loaded successfully!'))
        self.stdout.write('Admin login: admin@bookstore.com / admin123')
        self.stdout.write('User login: john@example.com / password123')
"""

# ============================================================================
# MAIN PROJECT URLS (bookstore_project/urls.py)
# ============================================================================
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('bookstore.urls')),
]
"""

# ============================================================================
# SETUP INSTRUCTIONS
# ============================================================================
"""
COMPLETE SETUP INSTRUCTIONS:

1. Create Django project:
   django-admin startproject bookstore_project
   cd bookstore_project

2. Create app:
   python manage.py startapp bookstore

3. Install packages:
   pip install django pillow django-crispy-forms crispy-bootstrap5

4. Copy code to files:
   - Copy models code to bookstore/models.py
   - Copy views code to bookstore/views.py
   - Copy forms code to bookstore/forms.py
   - Copy admin code to bookstore/admin.py
   - Copy app URLs to bookstore/urls.py
   - Copy settings to bookstore_project/settings.py
   - Copy main URLs to bookstore_project/urls.py

5. Create management command:
   mkdir -p bookstore/management/commands
   Copy sample data command to bookstore/management/commands/load_sample_data.py

6. Run migrations:
   python manage.py makemigrations
   python manage.py migrate

7. Load sample data:
   python manage.py load_sample_data

8. Run server:
   python manage.py runserver

9. Access at http://127.0.0.1:8000/

FEATURES:
- User authentication (register, login, logout)
- Book browsing with search and filtering
- Shopping cart functionality
- Order management
- Admin panel for book management
- Responsive design

CREDENTIALS:
- Admin: admin@bookstore.com / admin123
- User: john@example.com / password123
"""

print("Django Bookstore Project - Complete Implementation")
print("=" * 50)
print("This file contains all the code needed to recreate the MERN bookstore project in Django.")
print("Follow the setup instructions at the bottom to implement the project.")
print("=" * 50) 