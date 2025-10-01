#!/usr/bin/env python3
"""
WhatsApp Multiple Images Test
Tests sending ALL product images via WhatsApp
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

def test_multiple_images():
    """Test sending multiple product images via WhatsApp"""
    
    print("📸 WhatsApp Multiple Images Test")
    print("=" * 60)
    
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
        name='Luxury Sofa Collection',
        defaults={
            'slug': 'luxury-sofa-collection',
            'description': 'Premium luxury sofa collection with multiple viewing angles and detailed craftsmanship',
            'price': 75000.00,
            'category': category,
            'dimensions': '220cm x 95cm x 90cm',
            'materials': 'Italian leather, solid oak frame, premium cushioning',
            'in_stock': True,
            'featured': True
        }
    )
    
    print(f"✅ Product: {product.name}")
    print(f"💰 Price: ₹{product.price:,}")
    print()
    
    # Create multiple sample product images (simulating a real product gallery)
    sample_images = [
        {
            'url': 'https://images.unsplash.com/photo-1586023492125-27b2c045efd7?w=800&h=600&fit=crop&crop=center',
            'description': 'Main front view'
        },
        {
            'url': 'https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=800&h=600&fit=crop&crop=center',
            'description': 'Living room setup'
        },
        {
            'url': 'https://images.unsplash.com/photo-1567538096630-e0c55bd6374c?w=800&h=600&fit=crop&crop=center',
            'description': 'Showroom display'
        },
        {
            'url': 'https://images.unsplash.com/photo-1586023492125-27b2c045efd7?w=800&h=600&fit=crop&crop=faces',
            'description': 'Detail view'
        },
        {
            'url': 'https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=800&h=600&fit=crop&crop=edges',
            'description': 'Side angle'
        }
    ]
    
    print(f"📷 Testing with {len(sample_images)} product images:")
    for i, img in enumerate(sample_images, 1):
        print(f"   {i}. {img['description']}")
    print()
    
    # Test WhatsApp service
    whatsapp_service = WhatsAppService()
    
    # Test 1: Send multiple images with different captions
    print("1️⃣ Testing multiple images with custom captions...")
    
    image_urls = [img['url'] for img in sample_images]
    captions = [
        f"🏠 *{product.name}* - Main View\n\n💰 Price: ₹{product.price:,}\n📏 {product.dimensions}\n\nPremium quality furniture for your home! ✨",
        f"📸 *{product.name}* - Living Room Setup\n\nSee how it looks in a real home setting! 🏡",
        f"🏪 *{product.name}* - Showroom Display\n\nVisit our showroom to experience the quality firsthand! 🛋️",
        f"🔍 *{product.name}* - Detail View\n\nNotice the premium craftsmanship and attention to detail! 👌",
        f"📐 *{product.name}* - Side Angle\n\nPerfect proportions for any living space! 📏"
    ]
    
    multiple_result = whatsapp_service.send_multiple_images(
        "+918590313639",
        image_urls,
        captions
    )
    
    print(f"📊 Multiple Images Result:")
    print(f"   ✅ Success: {multiple_result['success']}")
    print(f"   📤 Sent: {multiple_result['total_sent']}/{multiple_result['total_attempted']}")
    print(f"   📧 Message IDs: {len(multiple_result['message_ids'])}")
    
    for i, msg_id in enumerate(multiple_result['message_ids'], 1):
        print(f"      {i}. {msg_id}")
    
    print()
    
    # Test 2: Complete quote system with all images
    print("2️⃣ Testing complete quote system with ALL images...")
    
    # Create a test quote
    quote_data = {
        'product': product,
        'name': 'Shibi Multi-Image Test',
        'email': 'shibi@example.com',
        'phone': '+918590313639',
        'address': '123 Luxury Street, Premium Area',
        'city': 'Mumbai',
        'state': 'Maharashtra',
        'zip_code': '400001',
        'quantity': 1,
        'message': 'I would love to see all angles of this beautiful sofa collection. Please send me complete details with all available images!',
        'status': 'pending'
    }
    
    quote = QuoteRequest.objects.create(**quote_data)
    print(f"✅ Quote created: #{quote.id}")
    
    # Send quote notification with ALL images
    notification_result = whatsapp_service.send_quote_notification(quote)
    
    customer_result = notification_result.get('customer_notification', {})
    admin_result = notification_result.get('admin_notification', {})
    
    print("📤 Quote notifications with ALL images:")
    
    if customer_result.get('success'):
        print(f"   ✅ Customer: {customer_result['total_sent']}/{customer_result['total_attempted']} images sent!")
        print(f"   📧 Customer Message IDs: {len(customer_result['message_ids'])}")
        for i, msg_id in enumerate(customer_result['message_ids'], 1):
            print(f"      {i}. {msg_id}")
    else:
        print(f"   ❌ Customer failed: {customer_result.get('error', 'Unknown error')}")
    
    print()
    
    if admin_result.get('success'):
        print("   ✅ Admin notification sent!")
        admin_msg_id = admin_result.get('data', {}).get('messages', [{}])[0].get('id', 'N/A')
        print(f"   📧 Admin Message ID: {admin_msg_id}")
    else:
        print(f"   ❌ Admin failed: {admin_result.get('error', 'Unknown error')}")
    
    print()
    print("=" * 60)
    
    # Calculate success rate
    customer_success = customer_result.get('success', False)
    admin_success = admin_result.get('success', False)
    total_customer_images = customer_result.get('total_sent', 0)
    
    if customer_success and admin_success and total_customer_images >= 3:
        print("🎉 MULTIPLE IMAGES WHATSAPP: COMPLETE SUCCESS!")
        print(f"✅ {total_customer_images} images sent to customer")
        print("✅ Admin notification sent")
        print("✅ Quote system with gallery working")
        print()
        print("📱 Check your WhatsApp for:")
        print("   • Multiple beautiful furniture images")
        print("   • Different captions for each image")
        print("   • Complete product gallery experience")
        print("   • Professional quote presentation")
        print()
        print("🎨 Your customers now get a COMPLETE visual experience!")
        return True
    else:
        print("⚠️  Some issues found:")
        if not customer_success:
            print("   ❌ Customer images failed")
        if not admin_success:
            print("   ❌ Admin notification failed")
        if total_customer_images < 3:
            print(f"   ⚠️  Only {total_customer_images} images sent (expected 3+)")
        return False

if __name__ == "__main__":
    print("🚀 Starting Multiple Images WhatsApp Test...")
    print()
    
    success = test_multiple_images()
    
    print("\n" + "=" * 60)
    if success:
        print("🏆 MULTIPLE IMAGES FEATURE: FULLY OPERATIONAL!")
        print()
        print("🎯 What this means for your business:")
        print("• Customers see ALL product angles")
        print("• Professional gallery-style presentation")
        print("• Higher engagement and conversion rates")
        print("• Complete visual product experience")
        print("• Competitive advantage with rich media")
        print()
        print("📈 Benefits:")
        print("• Reduced customer questions about product details")
        print("• Increased customer confidence in purchases")
        print("• Professional brand image")
        print("• Better customer experience")
    else:
        print("🔧 Some issues found - check the details above")
    
    print("\n📞 Next steps:")
    print("- Check WhatsApp for the complete image gallery")
    print("- Add real product photos to your database")
    print("- Test with different furniture categories")
    print("- Launch your visual quote system!")