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