from django.core.management.base import BaseCommand
from products.models import Category, Product, ProductImage
from django.core.files.base import ContentFile
import os

class Command(BaseCommand):
    help = 'Seed the database with sample furniture data'
    
    def handle(self, *args, **options):
        # Create categories
        categories_data = [
            {'name': 'Sofas', 'slug': 'sofas', 'description': 'Comfortable sofas for your living room'},
            {'name': 'Chairs', 'slug': 'chairs', 'description': 'Stylish chairs for every room'},
            {'name': 'Tables', 'slug': 'tables', 'description': 'Dining and coffee tables'},
            {'name': 'Beds', 'slug': 'beds', 'description': 'Comfortable beds for restful sleep'},
        ]
        
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults=cat_data
            )
            if created:
                self.stdout.write(f'Created category: {category.name}')
        
        # Create sample products
        products_data = [
            {
                'name': 'Modern Leather Sofa',
                'slug': 'modern-leather-sofa',
                'description': 'A comfortable modern leather sofa with premium cushioning.',
                'price': 29999,
                'original_price': 34999,
                'category': 'sofas',
                'dimensions': '200cm x 90cm x 85cm',
                'materials': 'Genuine Leather, Wood, Foam',
                'rating': 4.5,
                'review_count': 23,
                'featured': True
            },
            {
                'name': 'Wooden Dining Chair',
                'slug': 'wooden-dining-chair',
                'description': 'Elegant wooden dining chair with comfortable seating.',
                'price': 3499,
                'category': 'chairs',
                'dimensions': '45cm x 50cm x 85cm',
                'materials': 'Solid Wood, Fabric',
                'rating': 4.2,
                'review_count': 15,
                'featured': True
            },
            {
                'name': 'Coffee Table',
                'slug': 'coffee-table',
                'description': 'Modern coffee table with storage shelf.',
                'price': 8999,
                'category': 'tables',
                'dimensions': '120cm x 60cm x 45cm',
                'materials': 'MDF, Laminate',
                'rating': 4.0,
                'review_count': 8,
                'featured': False
            }
        ]
        
        for prod_data in products_data:
            category = Category.objects.get(slug=prod_data.pop('category'))
            product, created = Product.objects.get_or_create(
                slug=prod_data['slug'],
                defaults={**prod_data, 'category': category}
            )
            if created:
                self.stdout.write(f'Created product: {product.name}')
        
        self.stdout.write(
            self.style.SUCCESS('Successfully seeded database with sample data!')
        )