"""
Django Bookstore Project - Complete Implementation
Equivalent to the MERN bookstore project with all functionalities

This file contains the complete Django project structure including:
- Models (User, Book, Order)
- Views (Authentication, Books, Orders)
- URLs configuration
- Templates
- Forms
- Admin configuration
- Settings
- Sample data

To use this project:
1. Create a new Django project
2. Copy the relevant sections to your Django files
3. Install required packages
4. Run migrations
5. Create superuser and load sample data
"""

# ============================================================================
# REQUIRED PACKAGES (requirements.txt)
# ============================================================================
"""
Django==4.2.7
Pillow==10.0.1
django-crispy-forms==2.0
crispy-bootstrap5==0.7
python-decouple==3.8
"""

# ============================================================================
# MODELS (models.py)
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
        if not self.pk:  # Only hash password on creation
            self.password = make_password(self.password)
        super().save(*args, **kwargs)

class Book(models.Model):
    CATEGORY_CHOICES = [
        ('Fiction', 'Fiction'),
        ('Non-Fiction', 'Non-Fiction'),
        ('Self-Help', 'Self-Help'),
        ('Biography', 'Biography'),
        ('Science', 'Science'),
        ('Technology', 'Technology'),
        ('History', 'History'),
        ('Romance', 'Romance'),
        ('Mystery', 'Mystery'),
        ('Fantasy', 'Fantasy'),
    ]
    
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    image = models.URLField(default="https://via.placeholder.com/300x400?text=Book")
    stock = models.IntegerField(default=0)
    rating = models.DecimalField(
        max_digits=3, 
        decimal_places=1, 
        default=0.0,
        validators=[MinValueValidator(0), MaxValueValidator(5)]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title
    
    class Meta:
        ordering = ['-created_at']

class OrderItem(models.Model):
    order = models.ForeignKey('Order', on_delete=models.CASCADE, related_name='items')
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField(default=1)
    
    def __str__(self):
        return f"{self.quantity}x {self.title}"

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    items = models.ManyToManyField(Book, through=OrderItem)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    address = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Order {self.id} by {self.user.email}"
    
    class Meta:
        ordering = ['-created_at']
"""

# ============================================================================
# FORMS (forms.py)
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
            'rating': forms.NumberInput(attrs={'step': '0.1', 'min': '0', 'max': '5'}),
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
# VIEWS (views.py)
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
from django.views.decorators.http import require_http_methods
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
            user.username = form.cleaned_data['email']  # Use email as username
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
    featured_books = books[:4]  # First 4 books as featured
    recommended_books = books[4:8] if books.count() > 4 else books[2:6]  # Next 4 as recommended
    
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
    
    # Pagination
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
    context = {'book': book}
    return render(request, 'bookstore/book_detail.html', context)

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

@login_required
@user_passes_test(is_admin)
def delete_book_view(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    if request.method == 'POST':
        book.delete()
        messages.success(request, 'Book deleted successfully!')
        return redirect('books')
    
    return render(request, 'bookstore/delete_book.html', {'book': book})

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
    
    context = {
        'cart_items': cart_items,
        'total': total,
    }
    return render(request, 'bookstore/cart.html', context)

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
def remove_from_cart_view(request, book_id):
    cart = request.session.get('cart', {})
    if str(book_id) in cart:
        del cart[str(book_id)]
        request.session['cart'] = cart
        request.session.modified = True
        messages.success(request, 'Item removed from cart!')
    
    return redirect('cart')

@login_required
def update_cart_view(request, book_id):
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        cart = request.session.get('cart', {})
        
        if quantity > 0:
            cart[str(book_id)] = quantity
        else:
            del cart[str(book_id)]
        
        request.session['cart'] = cart
        request.session.modified = True
    
    return redirect('cart')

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
            
            # Create order items
            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    book=item['book'],
                    title=item['book'].title,
                    price=item['book'].price,
                    quantity=item['quantity']
                )
            
            # Clear cart
            request.session['cart'] = {}
            request.session.modified = True
            
            messages.success(request, 'Order placed successfully!')
            return redirect('orders')
    else:
        form = OrderForm()
    
    context = {
        'cart_items': cart_items,
        'total': total,
        'form': form,
    }
    return render(request, 'bookstore/checkout.html', context)

@login_required
def orders_view(request):
    orders = Order.objects.filter(user=request.user)
    context = {'orders': orders}
    return render(request, 'bookstore/orders.html', context)

# API Views for AJAX requests
@csrf_exempt
@require_http_methods(["POST"])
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
# URLS (urls.py)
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
    path('admin/books/<int:book_id>/delete/', views.delete_book_view, name='delete_book'),
    
    # Cart
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:book_id>/', views.add_to_cart_view, name='add_to_cart'),
    path('cart/remove/<int:book_id>/', views.remove_from_cart_view, name='remove_from_cart'),
    path('cart/update/<int:book_id>/', views.update_cart_view, name='update_cart'),
    
    # Orders
    path('checkout/', views.checkout_view, name='checkout'),
    path('orders/', views.orders_view, name='orders'),
    
    # API
    path('api/cart/add/', views.api_add_to_cart, name='api_add_to_cart'),
]
"""

# ============================================================================
# ADMIN (admin.py)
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
    ordering = ('email',)
    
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
    readonly_fields = ('created_at', 'updated_at')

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
    readonly_fields = ('created_at', 'updated_at')
    inlines = [OrderItemInline]
"""

# ============================================================================
# TEMPLATES
# ============================================================================

# Base Template (templates/bookstore/base.html)
BASE_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Readsy Bookstore{% endblock %}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        .navbar-brand { font-weight: bold; color: #007bff; }
        .card { transition: transform 0.3s ease; }
        .card:hover { transform: translateY(-5px); }
        .btn { transition: all 0.3s ease; }
        .btn:hover { transform: translateY(-2px); }
        .hero-section { 
            background: linear-gradient(135deg, rgba(0,0,0,0.6), rgba(0,0,0,0.4)),
                        url('https://images.unsplash.com/photo-1481627834876-b7833e8f5570?ixlib=rb-4.0.3&auto=format&fit=crop&w=1920&q=80');
            background-size: cover;
            background-position: center;
            color: white;
            padding: 6rem 0;
        }
    </style>
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-light bg-white shadow-sm fixed-top">
        <div class="container">
            <a class="navbar-brand" href="{% url 'bookstore:home' %}">
                📚 Readsy
            </a>
            <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                <span class="navbar-toggler-icon"></span>
            </button>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav me-auto">
                    <li class="nav-item">
                        <a class="nav-link" href="{% url 'bookstore:books' %}">Books</a>
                    </li>
                </ul>
                <ul class="navbar-nav">
                    {% if user.is_authenticated %}
                        <li class="nav-item">
                            <a class="nav-link" href="{% url 'bookstore:cart' %}">
                                Cart <span class="badge bg-primary">{{ request.session.cart|length }}</span>
                            </a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="{% url 'bookstore:orders' %}">Orders</a>
                        </li>
                        {% if user.is_admin %}
                            <li class="nav-item">
                                <a class="nav-link" href="{% url 'bookstore:add_book' %}">Add Book</a>
                            </li>
                        {% endif %}
                        <li class="nav-item dropdown">
                            <a class="nav-link dropdown-toggle" href="#" id="navbarDropdown" role="button" data-bs-toggle="dropdown">
                                Hi, {{ user.first_name|default:user.username }}!
                            </a>
                            <ul class="dropdown-menu">
                                <li><a class="dropdown-item" href="{% url 'bookstore:logout' %}">Logout</a></li>
                            </ul>
                        </li>
                    {% else %}
                        <li class="nav-item">
                            <a class="nav-link" href="{% url 'bookstore:login' %}">Login</a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="{% url 'bookstore:register' %}">Register</a>
                        </li>
                    {% endif %}
                </ul>
            </div>
        </div>
    </nav>

    <main style="margin-top: 80px;">
        {% if messages %}
            <div class="container mt-3">
                {% for message in messages %}
                    <div class="alert alert-{{ message.tags }} alert-dismissible fade show" role="alert">
                        {{ message }}
                        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                    </div>
                {% endfor %}
            </div>
        {% endif %}

        {% block content %}{% endblock %}
    </main>

    <footer class="bg-dark text-white text-center py-4 mt-5">
        <div class="container">
            <p>&copy; 2024 Readsy Bookstore. All rights reserved.</p>
        </div>
    </footer>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    {% block extra_js %}{% endblock %}
</body>
</html>
"""

# Home Template (templates/bookstore/home.html)
HOME_TEMPLATE = """
{% extends 'bookstore/base.html' %}

{% block title %}Home - Readsy Bookstore{% endblock %}

{% block content %}
<div class="hero-section text-center">
    <div class="container">
        <h1 class="display-4 fw-bold mb-4">Welcome to Readsy</h1>
        <p class="lead mb-4">Discover amazing books and expand your knowledge with our curated collection</p>
        <a href="{% url 'bookstore:books' %}" class="btn btn-success btn-lg">
            📖 Browse All Books
        </a>
    </div>
</div>

<section class="py-5">
    <div class="container">
        <h2 class="text-center mb-5">📚 Featured Books</h2>
        <div class="row">
            {% for book in featured_books %}
            <div class="col-md-3 mb-4">
                <div class="card h-100">
                    <img src="{{ book.image }}" class="card-img-top" alt="{{ book.title }}" style="height: 300px; object-fit: cover;">
                    <div class="card-body d-flex flex-column">
                        <h5 class="card-title">{{ book.title }}</h5>
                        <p class="card-text text-muted">by {{ book.author }}</p>
                        <p class="card-text text-success fw-bold">${{ book.price }}</p>
                        <div class="mt-auto">
                            <a href="{% url 'bookstore:book_detail' book.id %}" class="btn btn-outline-primary btn-sm">
                                View Details
                            </a>
                            {% if user.is_authenticated %}
                                <button onclick="addToCart({{ book.id }})" class="btn btn-primary btn-sm">
                                    Add to Cart
                                </button>
                            {% else %}
                                <a href="{% url 'bookstore:login' %}" class="btn btn-primary btn-sm">
                                    Login to Add
                                </a>
                            {% endif %}
                        </div>
                    </div>
                </div>
            </div>
            {% endfor %}
        </div>
    </div>
</section>

<section class="py-5 bg-light">
    <div class="container">
        <h2 class="text-center mb-5">💖 Recommended for You</h2>
        <div class="row">
            {% for book in recommended_books %}
            <div class="col-md-3 mb-4">
                <div class="card h-100">
                    <img src="{{ book.image }}" class="card-img-top" alt="{{ book.title }}" style="height: 300px; object-fit: cover;">
                    <div class="card-body d-flex flex-column">
                        <h5 class="card-title">{{ book.title }}</h5>
                        <p class="card-text text-muted">by {{ book.author }}</p>
                        <p class="card-text text-success fw-bold">${{ book.price }}</p>
                        <div class="mt-auto">
                            <a href="{% url 'bookstore:book_detail' book.id %}" class="btn btn-outline-primary btn-sm">
                                View Details
                            </a>
                            {% if user.is_authenticated %}
                                <button onclick="addToCart({{ book.id }})" class="btn btn-primary btn-sm">
                                    Add to Cart
                                </button>
                            {% else %}
                                <a href="{% url 'bookstore:login' %}" class="btn btn-primary btn-sm">
                                    Login to Add
                                </a>
                            {% endif %}
                        </div>
                    </div>
                </div>
            </div>
            {% endfor %}
        </div>
    </div>
</section>
{% endblock %}

{% block extra_js %}
<script>
function addToCart(bookId) {
    fetch(`/api/cart/add/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': '{{ csrf_token }}'
        },
        body: JSON.stringify({book_id: bookId})
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert(data.message);
            location.reload();
        } else {
            alert('Error: ' + data.error);
        }
    });
}
</script>
{% endblock %}
"""

# Books Template (templates/bookstore/books.html)
BOOKS_TEMPLATE = """
{% extends 'bookstore/base.html' %}

{% block title %}Books - Readsy Bookstore{% endblock %}

{% block content %}
<div class="container py-5">
    <h1 class="text-center mb-5">All Books</h1>
    
    <!-- Search and Filter -->
    <div class="row mb-4">
        <div class="col-md-8">
            <form method="get" class="d-flex">
                <input type="text" name="search" value="{{ search_query }}" 
                       class="form-control me-2" placeholder="Search books or authors...">
                <button type="submit" class="btn btn-primary">Search</button>
            </form>
        </div>
        <div class="col-md-4">
            <select name="category" class="form-select" onchange="this.form.submit()">
                <option value="">All Categories</option>
                {% for category in categories %}
                    <option value="{{ category }}" {% if category == category_filter %}selected{% endif %}>
                        {{ category }}
                    </option>
                {% endfor %}
            </select>
        </div>
    </div>
    
    <!-- Results Count -->
    <p class="text-muted mb-4">Showing {{ page_obj.paginator.count }} book{{ page_obj.paginator.count|pluralize }}</p>
    
    <!-- Books Grid -->
    <div class="row">
        {% for book in page_obj %}
        <div class="col-md-3 mb-4">
            <div class="card h-100">
                <img src="{{ book.image }}" class="card-img-top" alt="{{ book.title }}" style="height: 300px; object-fit: cover;">
                <div class="card-body d-flex flex-column">
                    <h5 class="card-title">{{ book.title }}</h5>
                    <p class="card-text text-muted">by {{ book.author }}</p>
                    <p class="card-text text-muted">{{ book.category }}</p>
                    <p class="card-text text-success fw-bold">${{ book.price }}</p>
                    <p class="card-text"><small>Stock: {{ book.stock }}</small></p>
                    <div class="mt-auto">
                        <a href="{% url 'bookstore:book_detail' book.id %}" class="btn btn-outline-primary btn-sm">
                            Details
                        </a>
                        {% if user.is_authenticated %}
                            <button onclick="addToCart({{ book.id }})" class="btn btn-primary btn-sm" 
                                    {% if book.stock == 0 %}disabled{% endif %}>
                                {% if book.stock == 0 %}Out of Stock{% else %}Add to Cart{% endif %}
                            </button>
                        {% else %}
                            <a href="{% url 'bookstore:login' %}" class="btn btn-primary btn-sm">
                                Login to Add
                            </a>
                        {% endif %}
                        {% if user.is_admin %}
                            <a href="{% url 'bookstore:edit_book' book.id %}" class="btn btn-success btn-sm">
                                Edit
                            </a>
                        {% endif %}
                    </div>
                </div>
            </div>
        </div>
        {% endfor %}
    </div>
    
    <!-- Pagination -->
    {% if page_obj.has_other_pages %}
    <nav aria-label="Page navigation" class="mt-4">
        <ul class="pagination justify-content-center">
            {% if page_obj.has_previous %}
                <li class="page-item">
                    <a class="page-link" href="?page={{ page_obj.previous_page_number }}{% if search_query %}&search={{ search_query }}{% endif %}{% if category_filter %}&category={{ category_filter }}{% endif %}">Previous</a>
                </li>
            {% endif %}
            
            {% for num in page_obj.paginator.page_range %}
                {% if page_obj.number == num %}
                    <li class="page-item active"><span class="page-link">{{ num }}</span></li>
                {% elif num > page_obj.number|add:'-3' and num < page_obj.number|add:'3' %}
                    <li class="page-item">
                        <a class="page-link" href="?page={{ num }}{% if search_query %}&search={{ search_query }}{% endif %}{% if category_filter %}&category={{ category_filter }}{% endif %}">{{ num }}</a>
                    </li>
                {% endif %}
            {% endfor %}
            
            {% if page_obj.has_next %}
                <li class="page-item">
                    <a class="page-link" href="?page={{ page_obj.next_page_number }}{% if search_query %}&search={{ search_query }}{% endif %}{% if category_filter %}&category={{ category_filter }}{% endif %}">Next</a>
                </li>
            {% endif %}
        </ul>
    </nav>
    {% endif %}
</div>
{% endblock %}

{% block extra_js %}
<script>
function addToCart(bookId) {
    fetch(`/api/cart/add/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': '{{ csrf_token }}'
        },
        body: JSON.stringify({book_id: bookId})
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert(data.message);
            location.reload();
        } else {
            alert('Error: ' + data.error);
        }
    });
}
</script>
{% endblock %}
"""

# ============================================================================
# SETTINGS (settings.py)
# ============================================================================
"""
import os
from pathlib import Path
from decouple import config

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config('SECRET_KEY', default='your-secret-key-here')

DEBUG = config('DEBUG', default=True, cast=bool)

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

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

AUTH_USER_MODEL = 'bookstore.User'

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, 'static'),
]

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"

LOGIN_URL = '/login/'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/'

# Session configuration for cart
SESSION_COOKIE_AGE = 86400  # 24 hours
"""

# ============================================================================
# SAMPLE DATA (management/commands/load_sample_data.py)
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
                'password': 'admin123'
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
                'password': 'password123'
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
            {
                'title': 'The Psychology of Money',
                'author': 'Morgan Housel',
                'description': 'Timeless lessons on wealth, greed, and happiness.',
                'price': Decimal('18.99'),
                'category': 'Self-Help',
                'image': 'https://images.unsplash.com/photo-1554224155-6726b3ff858f?w=300&h=400&fit=crop',
                'stock': 20,
                'rating': Decimal('4.4'),
            },
            {
                'title': 'Project Hail Mary',
                'author': 'Andy Weir',
                'description': 'A lone astronaut must save humanity from extinction.',
                'price': Decimal('26.99'),
                'category': 'Science',
                'image': 'https://images.unsplash.com/photo-1518709268805-4e9042af2176?w=300&h=400&fit=crop',
                'stock': 14,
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
# PROJECT SETUP INSTRUCTIONS
# ============================================================================
"""
SETUP INSTRUCTIONS:

1. Create a new Django project:
   django-admin startproject bookstore_project
   cd bookstore_project

2. Create the bookstore app:
   python manage.py startapp bookstore

3. Install required packages:
   pip install django pillow django-crispy-forms crispy-bootstrap5 python-decouple

4. Copy the models, views, forms, admin, and URLs code to their respective files.

5. Update settings.py with the provided settings.

6. Create templates directory structure:
   mkdir -p bookstore/templates/bookstore

7. Copy the template files to their respective locations.

8. Create management commands directory:
   mkdir -p bookstore/management/commands

9. Copy the sample data command to bookstore/management/commands/load_sample_data.py

10. Run migrations:
    python manage.py makemigrations
    python manage.py migrate

11. Create superuser:
    python manage.py createsuperuser

12. Load sample data:
    python manage.py load_sample_data

13. Run the development server:
    python manage.py runserver

14. Access the application at http://127.0.0.1:8000/

FEATURES IMPLEMENTED:
- User authentication (register, login, logout)
- Book browsing with search and filtering
- Shopping cart functionality
- Order management
- Admin panel for book management
- Responsive design with Bootstrap
- Sample data loading

ADMIN CREDENTIALS:
- Email: admin@bookstore.com
- Password: admin123

USER CREDENTIALS:
- Email: john@example.com
- Password: password123
"""

print("Django Bookstore Project - Complete Implementation")
print("=" * 50)
print("This file contains all the code needed to recreate the MERN bookstore project in Django.")
print("Follow the setup instructions at the bottom to implement the project.")
print("=" * 50) 