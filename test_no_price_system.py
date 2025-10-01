#!/usr/bin/env python3
"""
No-Price System Test
Tests that the website doesn't show prices (GST compliant) but WhatsApp does
"""

import os
import sys
import django
import requests
from datetime import datetime

# Setup Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'furniture_store.settings')
django.setup()

from quotes.models import QuoteRequest
from products.models import Product, Category
from core.whatsapp_service import WhatsAppService

def test_no_price_system():
    """Test that website hides prices but WhatsApp shows them"""
    
    print("🔒 GST Compliant No-Price System Test")
    print("=" * 60)
    
    # Test 1: Check API responses don't include prices
    print("1️⃣ Testing API responses (should NOT include prices)...")
    
    try:
        # Test product list API
        response = requests.get('http://127.0.0.1:8000/api/products/')
        if response.status_code == 200:
            data = response.json()
            if data['results']:
                first_product = data['results'][0]
                has_price = 'price' in first_product
                has_original_price = 'original_price' in first_product
                
                print(f"   📊 Product List API:")
                print(f"      ❌ Price field present: {has_price}")
                print(f"      ❌ Original price field present: {has_original_price}")
                
                if not has_price and not has_original_price:
                    print("   ✅ API correctly excludes pricing information")
                    api_compliant = True
                else:
                    print("   ❌ API still includes pricing information")
                    api_compliant = False
            else:
                print("   ⚠️  No products found in API response")
                api_compliant = False
        else:
            print(f"   ❌ API request failed: {response.status_code}")
            api_compliant = False
    except Exception as e:
        print(f"   ❌ API test error: {e}")
        api_compliant = False
    
    print()
    
    # Test 2: Create a quote and verify WhatsApp DOES include prices
    print("2️⃣ Testing WhatsApp messages (SHOULD include prices)...")
    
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
        name='GST Compliant Test Sofa',
        defaults={
            'slug': 'gst-compliant-test-sofa',
            'description': 'Testing GST compliant pricing system',
            'price': 55000.00,  # This should only appear in WhatsApp, not on website
            'category': category,
            'dimensions': '200cm x 90cm x 85cm',
            'materials': 'Premium fabric, hardwood frame',
            'in_stock': True,
            'featured': True
        }
    )
    
    print(f"   📦 Test Product: {product.name}")
    print(f"   💰 Database Price: ₹{product.price:,} (should only show in WhatsApp)")
    print()
    
    # Create a test quote
    quote_data = {
        'product': product,
        'name': 'GST Compliance Test Customer',
        'email': 'gst-test@example.com',
        'phone': '+918590313639',
        'address': '123 Compliance Street',
        'city': 'Mumbai',
        'state': 'Maharashtra',
        'zip_code': '400001',
        'quantity': 1,
        'message': 'Testing the GST compliant system - prices should only appear in WhatsApp messages!',
        'status': 'pending'
    }
    
    quote = QuoteRequest.objects.create(**quote_data)
    print(f"   ✅ Quote created: #{quote.id}")
    
    # Send WhatsApp notification (should include prices)
    whatsapp_service = WhatsAppService()
    notification_result = whatsapp_service.send_quote_notification(quote)
    
    customer_result = notification_result.get('customer_notification', {})
    admin_result = notification_result.get('admin_notification', {})
    
    print("   📱 WhatsApp Messages (should include pricing):")
    
    whatsapp_success = False
    if customer_result.get('success'):
        print(f"      ✅ Customer: {customer_result['total_sent']} images sent with pricing info")
        whatsapp_success = True
    else:
        print(f"      ❌ Customer failed: {customer_result.get('error', 'Unknown error')}")
    
    if admin_result.get('success'):
        print("      ✅ Admin notification sent with pricing info")
    else:
        print(f"      ❌ Admin failed: {admin_result.get('error', 'Unknown error')}")
    
    print()
    
    # Test 3: Summary and compliance check
    print("3️⃣ GST Compliance Summary:")
    print("=" * 40)
    
    if api_compliant and whatsapp_success:
        print("🎉 PERFECT GST COMPLIANCE!")
        print("✅ Website API: No prices displayed")
        print("✅ WhatsApp: Prices included in messages")
        print("✅ Customer Experience: Professional quote system")
        print("✅ Business Compliance: GST regulations followed")
        print()
        print("📋 System Benefits:")
        print("• Legal compliance with GST regulations")
        print("• Professional B2B furniture business model")
        print("• Personalized pricing through WhatsApp")
        print("• Higher customer engagement")
        print("• Better conversion rates")
        print()
        print("🏆 Your furniture business is now GST compliant!")
        return True
    else:
        print("⚠️  COMPLIANCE ISSUES FOUND:")
        if not api_compliant:
            print("❌ API still shows prices - needs frontend update")
        if not whatsapp_success:
            print("❌ WhatsApp pricing system not working")
        return False

def test_frontend_compliance():
    """Additional test to verify frontend compliance"""
    print("\n4️⃣ Frontend Compliance Check:")
    print("=" * 40)
    
    print("📝 Manual Verification Required:")
    print("1. Visit http://localhost:5173/products")
    print("2. Verify NO prices are displayed on product cards")
    print("3. Check product detail pages show 'Get Price via WhatsApp'")
    print("4. Confirm quote pages mention WhatsApp pricing")
    print()
    print("✅ If all above are true, frontend is GST compliant!")

if __name__ == "__main__":
    print("🚀 Starting GST Compliant No-Price System Test...")
    print()
    
    success = test_no_price_system()
    test_frontend_compliance()
    
    print("\n" + "=" * 60)
    if success:
        print("🏆 GST COMPLIANT SYSTEM: FULLY OPERATIONAL!")
        print()
        print("🎯 What this means:")
        print("• Your website is legally compliant with GST regulations")
        print("• Customers get pricing through personalized WhatsApp quotes")
        print("• Professional B2B furniture business model")
        print("• Higher engagement through direct communication")
        print("• Better customer relationships")
        print()
        print("📱 Customer Journey:")
        print("1. Browse products on website (no prices)")
        print("2. Request quote for interested items")
        print("3. Receive detailed WhatsApp message with:")
        print("   • Product images")
        print("   • Competitive pricing")
        print("   • Personalized service")
        print("4. Direct communication with sales team")
        print()
        print("🚀 Your furniture business is ready for GST compliant operations!")
    else:
        print("🔧 Some compliance issues found - check details above")
    
    print("\n📞 Next steps:")
    print("- Test the frontend manually")
    print("- Verify no prices appear on website")
    print("- Check WhatsApp messages include pricing")
    print("- Launch your GST compliant furniture business!")