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
            user.first_name = form.cleaned_data['name']  # Set first_name from name field
            user.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('bookstore:home')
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
                return redirect('bookstore:home')
            else:
                messages.error(request, 'Invalid credentials')
    else:
        form = UserLoginForm()
    
    return render(request, 'bookstore/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.success(request, 'Logged out successfully')
    return redirect('bookstore:home')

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
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Book added successfully!')
            return redirect('bookstore:books')
    else:
        form = BookForm()
    
    return render(request, 'bookstore/add_book.html', {'form': form})

@login_required
@user_passes_test(is_admin)
def edit_book_view(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, 'Book updated successfully!')
            return redirect('bookstore:book_detail', book_id=book.id)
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
        return redirect('bookstore:books')
    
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
        return redirect('bookstore:books')
    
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
            return redirect('bookstore:orders')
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
