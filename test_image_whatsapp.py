#!/usr/bin/env python3
"""
WhatsApp Image Message Test
Tests sending product images via WhatsApp
"""

import os
import sys
import django
from datetime import datetime

# Setup Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'furniture_store.settings')
django.setup()

from quotes.models import QuoteRequest
from products.models import Product, Category, ProductImage
from core.whatsapp_service import WhatsAppService

def test_whatsapp_with_images():
    """Test WhatsApp messages with product images"""
    
    print("📸 WhatsApp Image Message Test")
    print("=" * 50)
    
    # Get or create test data
    category, _ = Category.objects.get_or_create(
        name='Living Room',
        defaults={
            'slug': 'living-room',
            'description': 'Furniture for living room',
            'is_active': True
        }
    )
    
    product, created = Product.objects.get_or_create(
        name='Premium Sofa Set',
        defaults={
            'slug': 'premium-sofa-set',
            'description': 'Beautiful premium sofa set for living room with comfortable cushions and elegant design',
            'price': 45000.00,
            'category': category,
            'dimensions': '200cm x 90cm x 85cm',
            'materials': 'Premium fabric, hardwood frame',
            'in_stock': True,
            'featured': True
        }
    )
    
    # Add a sample product image (using a beautiful furniture image from Unsplash)
    sample_image_urls = [
        "https://images.unsplash.com/photo-1586023492125-27b2c045efd7?w=800&h=600&fit=crop&crop=center",  # Modern sofa
        "https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=800&h=600&fit=crop&crop=center",   # Living room setup
        "https://images.unsplash.com/photo-1567538096630-e0c55bd6374c?w=800&h=600&fit=crop&crop=center",  # Furniture showroom
    ]
    
    print(f"✅ Product: {product.name}")
    print(f"💰 Price: ₹{product.price:,}")
    print()
    
    # Test WhatsApp service
    whatsapp_service = WhatsAppService()
    
    print("📱 Testing WhatsApp image messages...")
    print()
    
    # Test 1: Send image with caption to customer
    print("1️⃣ Testing customer image message...")
    customer_message = f"""
🏠 *Premium Furniture Quote*

Hello! Here's the {product.name} you're interested in.

💰 Price: ₹{product.price:,}
📏 Dimensions: {product.dimensions}
🪑 Materials: {product.materials}

Our team will contact you soon with a detailed quote!

Best regards,
FurniCraft Team ✨
    """.strip()
    
    # Test with first sample image
    test_image_url = sample_image_urls[0]
    print(f"📸 Image URL: {test_image_url}")
    
    customer_result = whatsapp_service.send_image_message(
        "+918590313639",
        test_image_url,
        customer_message
    )
    
    if customer_result['success']:
        print("   ✅ Customer image message sent!")
        message_id = customer_result.get('data', {}).get('messages', [{}])[0].get('id', 'N/A')
        print(f"   📧 Message ID: {message_id}")
    else:
        print(f"   ❌ Failed: {customer_result.get('error', 'Unknown error')}")
    
    print()
    
    # Test 2: Send different image to admin
    print("2️⃣ Testing admin image message...")
    admin_message = f"""
🔔 *Product Showcase Test*

📦 Product: {product.name}
💰 Price: ₹{product.price:,}
📊 Status: Available
🎯 Test: WhatsApp Image Integration

This is a test of our new image messaging feature!
    """.strip()
    
    # Test with second sample image
    test_image_url_2 = sample_image_urls[1]
    print(f"📸 Image URL: {test_image_url_2}")
    
    admin_result = whatsapp_service.send_image_message(
        "+918590313639",  # Same number for testing
        test_image_url_2,
        admin_message
    )
    
    if admin_result['success']:
        print("   ✅ Admin image message sent!")
        message_id = admin_result.get('data', {}).get('messages', [{}])[0].get('id', 'N/A')
        print(f"   📧 Message ID: {message_id}")
    else:
        print(f"   ❌ Failed: {admin_result.get('error', 'Unknown error')}")
    
    print()
    
    # Test 3: Test the complete quote system with images
    print("3️⃣ Testing complete quote system with images...")
    
    # Create a test quote
    quote_data = {
        'product': product,
        'name': 'Shibi Image Test',
        'email': 'shibi@example.com',
        'phone': '+918590313639',
        'address': '123 Test Street, Test Area',
        'city': 'Mumbai',
        'state': 'Maharashtra',
        'zip_code': '400001',
        'quantity': 1,
        'message': 'Testing the new image feature for WhatsApp quotes!',
        'status': 'pending'
    }
    
    quote = QuoteRequest.objects.create(**quote_data)
    print(f"✅ Quote created: #{quote.id}")
    
    # Send quote notification with images
    notification_result = whatsapp_service.send_quote_notification(quote)
    
    customer_result = notification_result.get('customer_notification', {})
    admin_result = notification_result.get('admin_notification', {})
    
    print("📤 Quote notifications with images:")
    
    if customer_result.get('success'):
        print("   ✅ Customer quote with image sent!")
        message_id = customer_result.get('data', {}).get('messages', [{}])[0].get('id', 'N/A')
        print(f"   📧 Customer Message ID: {message_id}")
    else:
        print(f"   ❌ Customer failed: {customer_result.get('error', 'Unknown error')}")
    
    if admin_result.get('success'):
        print("   ✅ Admin quote with image sent!")
        message_id = admin_result.get('data', {}).get('messages', [{}])[0].get('id', 'N/A')
        print(f"   📧 Admin Message ID: {message_id}")
    else:
        print(f"   ❌ Admin failed: {admin_result.get('error', 'Unknown error')}")
    
    print()
    print("=" * 50)
    
    success_count = sum([
        customer_result.get('success', False),
        admin_result.get('success', False)
    ])
    
    if success_count >= 2:
        print("🎉 IMAGE WHATSAPP INTEGRATION SUCCESS!")
        print("✅ Customer image messages working")
        print("✅ Admin image messages working")
        print("✅ Quote system with images working")
        print()
        print("📱 Check your WhatsApp for beautiful furniture images!")
        return True
    else:
        print("⚠️  Some image messages failed")
        print("Check the error details above")
        return False

if __name__ == "__main__":
    print("🚀 Starting WhatsApp Image Integration Test...")
    print()
    
    success = test_whatsapp_with_images()
    
    print("\n" + "=" * 50)
    if success:
        print("🏆 WHATSAPP IMAGE FEATURE: FULLY OPERATIONAL!")
        print()
        print("📋 What you should see on WhatsApp:")
        print("1. Beautiful furniture product images")
        print("2. Professional captions with product details")
        print("3. Quote confirmations with product photos")
        print("4. Admin notifications with visual context")
        print()
        print("🎨 Your furniture business now sends stunning visual quotes!")
    else:
        print("🔧 Some issues found - check the details above")
    
    print("\n📞 Next steps:")
    print("- Check WhatsApp on +918590313639 for image messages")
    print("- Add real product photos to your database")
    print("- Customize image captions for your brand")
    print("- Test with different furniture categories")