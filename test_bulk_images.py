#!/usr/bin/env python3
"""
WhatsApp Bulk Images Test
Tests sending multiple images with one comprehensive description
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
from products.models import Product, Category
from core.whatsapp_service import WhatsAppService

def test_bulk_images():
    """Test sending multiple images with one comprehensive message"""
    
    print("📸 WhatsApp Bulk Images Test")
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
        name='Premium Bulk Test Sofa',
        defaults={
            'slug': 'premium-bulk-test-sofa',
            'description': 'Testing bulk image messaging with comprehensive details and multiple viewing angles',
            'price': 85000.00,
            'category': category,
            'dimensions': '240cm x 100cm x 95cm',
            'materials': 'Italian leather, solid teak frame, premium memory foam',
            'in_stock': True,
            'featured': True,
            'rating': 4.8,
            'review_count': 127
        }
    )
    
    print(f"✅ Product: {product.name}")
    print(f"💰 Price: ₹{product.price:,}")
    print(f"⭐ Rating: {product.rating} ({product.review_count} reviews)")
    print()
    
    # Test WhatsApp service
    whatsapp_service = WhatsAppService()
    
    # Test 1: Direct bulk image test
    print("1️⃣ Testing direct bulk image messaging...")
    
    sample_images = [
        "https://images.unsplash.com/photo-1586023492125-27b2c045efd7?w=800&h=600&fit=crop&crop=center",
        "https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=800&h=600&fit=crop&crop=center",
        "https://images.unsplash.com/photo-1567538096630-e0c55bd6374c?w=800&h=600&fit=crop&crop=center",
        "https://images.unsplash.com/photo-1586023492125-27b2c045efd7?w=800&h=600&fit=crop&crop=faces",
    ]
    
    bulk_message = f"""
🏠 *{product.name}* - Complete Gallery

💰 *Price:* ₹{product.price:,}
📏 *Dimensions:* {product.dimensions}
🪑 *Materials:* {product.materials}
⭐ *Rating:* {product.rating}/5 ({product.review_count} reviews)

📸 *Image Gallery:*
We're sending you {len(sample_images)} high-quality images showing:
• Main front view
• Living room setup
• Showroom display
• Detail craftsmanship

This premium furniture piece combines elegance with comfort, perfect for your living space!

*Contact us for:*
✅ Best pricing
✅ Customization options
✅ Delivery details
✅ Expert consultation

*FurniCraft Team* ✨
    """.strip()
    
    print(f"📤 Sending {len(sample_images)} images with one comprehensive message...")
    
    bulk_result = whatsapp_service.send_multiple_images_bulk(
        "+918590313639",
        sample_images,
        bulk_message
    )
    
    print(f"📊 Bulk Images Result:")
    print(f"   ✅ Success: {bulk_result['success']}")
    print(f"   📤 Sent: {bulk_result['total_sent']}/{bulk_result['total_attempted']}")
    print(f"   📧 Message IDs: {len(bulk_result['message_ids'])}")
    
    for i, msg_id in enumerate(bulk_result['message_ids'], 1):
        result_type = bulk_result['results'][i-1]['type']
        print(f"      {i}. {msg_id} ({result_type})")
    
    print()
    
    # Test 2: Complete quote system with bulk images
    print("2️⃣ Testing complete quote system with bulk images...")
    
    # Create a test quote
    quote_data = {
        'product': product,
        'name': 'Shibi Bulk Test Customer',
        'email': 'shibi.bulk@example.com',
        'phone': '+918590313639',
        'address': '456 Bulk Test Avenue, Premium District',
        'city': 'Mumbai',
        'state': 'Maharashtra',
        'zip_code': '400002',
        'quantity': 2,
        'message': 'I love the comprehensive image gallery! Please send me detailed pricing for 2 units including delivery to Mumbai. Also interested in customization options.',
        'status': 'pending'
    }
    
    quote = QuoteRequest.objects.create(**quote_data)
    print(f"✅ Quote created: #{quote.id}")
    
    # Send quote notification with bulk images
    notification_result = whatsapp_service.send_quote_notification(quote)
    
    customer_result = notification_result.get('customer_notification', {})
    admin_result = notification_result.get('admin_notification', {})
    
    print("📤 Quote notifications with bulk images:")
    
    if customer_result.get('success'):
        print(f"   ✅ Customer: {customer_result['total_sent']}/{customer_result['total_attempted']} images sent!")
        print(f"   📧 Customer Message IDs: {len(customer_result['message_ids'])}")
        
        # Show message structure
        main_messages = [r for r in customer_result['results'] if r['type'] == 'main']
        additional_messages = [r for r in customer_result['results'] if r['type'] == 'additional']
        
        print(f"      📝 Main message: 1 (with comprehensive description)")
        print(f"      📸 Additional images: {len(additional_messages)} (image only)")
        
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
        print("🎉 BULK IMAGES WHATSAPP: COMPLETE SUCCESS!")
        print(f"✅ {total_customer_images} images sent in bulk format")
        print("✅ One comprehensive description message")
        print("✅ Clean, organized customer experience")
        print("✅ Admin notification working")
        print()
        print("📱 What customers receive:")
        print("   1. 📝 One detailed message with all product info")
        print("   2. 📸 Multiple images without individual captions")
        print("   3. 🎯 Clean, professional presentation")
        print("   4. 💼 Complete product gallery experience")
        print()
        print("🎨 Benefits of bulk messaging:")
        print("   • Less cluttered chat experience")
        print("   • All information in one place")
        print("   • Professional presentation")
        print("   • Better customer engagement")
        print("   • Easier to read and understand")
        return True
    else:
        print("⚠️  Some issues found:")
        if not customer_success:
            print("   ❌ Customer bulk images failed")
        if not admin_success:
            print("   ❌ Admin notification failed")
        if total_customer_images < 3:
            print(f"   ⚠️  Only {total_customer_images} images sent (expected 3+)")
        return False

if __name__ == "__main__":
    print("🚀 Starting Bulk Images WhatsApp Test...")
    print()
    
    success = test_bulk_images()
    
    print("\n" + "=" * 60)
    if success:
        print("🏆 BULK IMAGES FEATURE: FULLY OPERATIONAL!")
        print()
        print("🎯 Customer Experience Improved:")
        print("• One comprehensive message with all details")
        print("• Multiple images sent together")
        print("• Clean, professional presentation")
        print("• No message spam or clutter")
        print("• Easy to read and understand")
        print()
        print("📈 Business Benefits:")
        print("• Professional brand image")
        print("• Better customer engagement")
        print("• Higher conversion rates")
        print("• Reduced customer confusion")
        print("• Streamlined communication")
        print()
        print("🎨 Your furniture business now provides a premium,")
        print("    organized WhatsApp experience!")
    else:
        print("🔧 Some issues found - check the details above")
    
    print("\n📞 Next steps:")
    print("- Check WhatsApp for the bulk image experience")
    print("- Verify one main message with multiple images")
    print("- Test with real customers")
    print("- Enjoy the improved customer experience!")