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
    path('manage/books/add/', views.add_book_view, name='add_book'),
    path('manage/books/<int:book_id>/edit/', views.edit_book_view, name='edit_book'),
    path('manage/books/<int:book_id>/delete/', views.delete_book_view, name='delete_book'),
    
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