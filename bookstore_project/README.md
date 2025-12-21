# Readsy Bookstore - Django Project

A complete Django-based bookstore web application with user authentication, book management, shopping cart, and order processing.

## Features

- **User Authentication**: Register, login, and logout functionality
- **Book Management**: Browse, search, and filter books by category
- **Shopping Cart**: Add/remove books, update quantities
- **Order Processing**: Checkout and order management
- **Admin Panel**: Manage books, users, and orders
- **Responsive Design**: Modern UI with Bootstrap 5
- **Search & Filtering**: Find books by title, author, or category
- **Pagination**: Navigate through large book collections

## Technology Stack

- **Backend**: Django 4.2.7
- **Frontend**: Bootstrap 5, HTML5, CSS3, JavaScript
- **Database**: SQLite (default)
- **Forms**: Django Crispy Forms with Bootstrap 5
- **Authentication**: Django's built-in authentication system

## Installation & Setup

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Step 1: Clone or Download the Project

```bash
# If you have the project files, navigate to the project directory
cd bookstore_project
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Run Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 4: Load Sample Data

```bash
python manage.py load_sample_data
```

This will create:
- Admin user: `admin@bookstore.com` / `admin123`
- Regular user: `john@example.com` / `password123`
- 6 sample books with images and details

### Step 5: Run the Development Server

```bash
python manage.py runserver
```

### Step 6: Access the Application

Open your web browser and navigate to:
- **Main Application**: http://127.0.0.1:8000/
- **Admin Panel**: http://127.0.0.1:8000/admin/

## Usage

### For Regular Users

1. **Register/Login**: Create an account or login with existing credentials
2. **Browse Books**: View all available books with search and filtering options
3. **Add to Cart**: Add books to your shopping cart
4. **Checkout**: Complete your purchase with shipping address
5. **View Orders**: Track your order history and status

### For Admin Users

1. **Login as Admin**: Use admin credentials to access admin features
2. **Add Books**: Add new books to the inventory
3. **Edit Books**: Update book information, prices, and stock
4. **Manage Orders**: View and update order statuses
5. **User Management**: Monitor user accounts and activities

## Project Structure

```
bookstore_project/
├── bookstore/                 # Main Django app
│   ├── models.py             # Database models
│   ├── views.py              # View functions
│   ├── forms.py              # Form classes
│   ├── admin.py              # Admin configuration
│   ├── urls.py               # URL patterns
│   └── templates/bookstore/  # HTML templates
├── bookstore_project/        # Django project settings
│   ├── settings.py           # Project configuration
│   └── urls.py               # Main URL configuration
├── manage.py                 # Django management script
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## Models

### User Model
- Custom user model extending Django's AbstractUser
- Email-based authentication
- Admin flag for role-based access

### Book Model
- Title, author, description
- Price, category, stock quantity
- Rating system (0-5 stars)
- Image URL for book covers
- Timestamps for creation and updates

### Order Model
- User relationship
- Total amount
- Shipping address
- Order status (pending, processing, shipped, delivered, cancelled)
- Timestamps

### OrderItem Model
- Links orders to books
- Quantity and price at time of purchase
- Preserves book information for order history

## API Endpoints

- `POST /api/cart/add/` - Add book to cart via AJAX
- All other functionality uses standard Django views

## Customization

### Adding New Categories
Edit the `CATEGORY_CHOICES` in `bookstore/models.py`:

```python
CATEGORY_CHOICES = [
    ('Fiction', 'Fiction'),
    ('Non-Fiction', 'Non-Fiction'),
    # Add your new categories here
    ('Your-Category', 'Your Category'),
]
```

### Styling
- Modify CSS in `templates/bookstore/base.html`
- Update Bootstrap classes for different styling
- Add custom CSS files to the static directory

### Database
- Change database settings in `settings.py` for production
- Use PostgreSQL, MySQL, or other databases as needed

## Deployment

### Production Settings
1. Set `DEBUG = False` in settings.py
2. Configure `ALLOWED_HOSTS`
3. Set up a production database
4. Configure static files serving
5. Set up environment variables for sensitive data

### Environment Variables
Create a `.env` file for sensitive configuration:

```
SECRET_KEY=your-secret-key-here
DEBUG=False
DATABASE_URL=your-database-url
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For issues and questions:
1. Check the Django documentation
2. Review the code comments
3. Create an issue in the repository

## Credits

- **Django**: Web framework
- **Bootstrap**: CSS framework
- **Unsplash**: Sample book images
- **Font Awesome**: Icons

---

**Happy Reading! 📚** 