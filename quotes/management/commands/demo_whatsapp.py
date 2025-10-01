from django.core.management.base import BaseCommand
from django.conf import settings
from products.models import Product
from quotes.models import QuoteRequest

class Command(BaseCommand):
    help = 'Demo WhatsApp integration with mock data (no real API calls)'
    
    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('🚀 WhatsApp Integration Demo')
        )
        self.stdout.write('=' * 50)
        
        # Check if we have products
        products = Product.objects.all()
        if not products.exists():
            self.stdout.write(
                self.style.ERROR('No products found. Run: python manage.py seed_data')
            )
            return
        
        # Get first product
        product = products.first()
        
        # Create a demo quote request
        demo_quote = QuoteRequest(
            product=product,
            name="John Doe",
            email="john@example.com",
            phone="+919876543210",
            address="123 Main Street",
            city="Mumbai",
            state="Maharashtra",
            zip_code="400001",
            message="I'm interested in this furniture piece. Please provide a quote.",
            quantity=1,
            status="pending"
        )
        
        self.stdout.write('\n📋 Demo Quote Request:')
        self.stdout.write(f'Customer: {demo_quote.name}')
        self.stdout.write(f'Product: {demo_quote.product.name}')
        self.stdout.write(f'Phone: {demo_quote.phone}')
        self.stdout.write(f'Quantity: {demo_quote.quantity}')
        self.stdout.write(f'Total Value: ₹{demo_quote.product.price * demo_quote.quantity:,}')
        
        # Show what the WhatsApp messages would look like
        self.stdout.write('\n' + '='*50)
        self.stdout.write('📱 Customer WhatsApp Message Preview:')
        self.stdout.write('='*50)
        
        customer_message = f"""🏠 *Furniture Quote Request Received*

Hello {demo_quote.name}!

Thank you for your interest in our {demo_quote.product.name}.

*Your Request Details:*
📦 Product: {demo_quote.product.name}
💰 Price: ₹{demo_quote.product.price:,}
📊 Quantity: {demo_quote.quantity}
📍 Location: {demo_quote.city}, {demo_quote.state}

Our team will contact you within 24 hours with a customized quote including delivery charges and any applicable discounts.

*Next Steps:*
1. Our sales team will call you shortly
2. We'll provide detailed pricing
3. Schedule delivery if you proceed

Thank you for choosing our furniture store!

Best regards,
FurniCraft Team"""
        
        self.stdout.write(customer_message)
        
        self.stdout.write('\n' + '='*50)
        self.stdout.write('👨‍💼 Admin WhatsApp Message Preview:')
        self.stdout.write('='*50)
        
        admin_message = f"""🔔 *New Quote Request*

*Customer Details:*
👤 Name: {demo_quote.name}
📧 Email: {demo_quote.email}
📱 Phone: {demo_quote.phone}
📍 Address: {demo_quote.address}, {demo_quote.city}, {demo_quote.state} - {demo_quote.zip_code}

*Product Details:*
📦 Product: {demo_quote.product.name}
💰 Price: ₹{demo_quote.product.price:,}
📊 Quantity: {demo_quote.quantity}
💵 Total Value: ₹{demo_quote.product.price * demo_quote.quantity:,}

*Message:*
{demo_quote.message or 'No additional message'}

*Action Required:*
Please contact the customer within 24 hours.

Quote ID: #123"""
        
        self.stdout.write(admin_message)
        
        self.stdout.write('\n' + '='*50)
        self.stdout.write('🔧 Configuration Status:')
        self.stdout.write('='*50)
        
        # Check configuration
        access_token = getattr(settings, 'WHATSAPP_ACCESS_TOKEN', 'Not set')
        phone_id = getattr(settings, 'WHATSAPP_PHONE_NUMBER_ID', 'Not set')
        admin_phone = getattr(settings, 'ADMIN_PHONE_NUMBER', 'Not set')
        
        token_status = "✅ Configured" if access_token and access_token != 'your-whatsapp-token' else "❌ Not configured"
        phone_status = "✅ Configured" if phone_id and phone_id != 'your-phone-number-id' else "❌ Not configured"
        admin_status = "✅ Configured" if admin_phone and admin_phone != '+919876543210' else "❌ Not configured"
        
        self.stdout.write(f'Access Token: {token_status}')
        self.stdout.write(f'Phone Number ID: {phone_status}')
        self.stdout.write(f'Admin Phone: {admin_status}')
        
        if token_status == "❌ Not configured":
            self.stdout.write('\n🔧 To configure WhatsApp:')
            self.stdout.write('1. Go to https://developers.facebook.com/')
            self.stdout.write('2. Create app and add WhatsApp Business API')
            self.stdout.write('3. Copy Access Token and Phone Number ID')
            self.stdout.write('4. Update backend/.env file')
            self.stdout.write('5. Run: python manage.py test_whatsapp')
        else:
            self.stdout.write('\n✅ WhatsApp is configured! Try submitting a quote request.')
        
        self.stdout.write('\n📚 For detailed setup instructions, see: FIND_WHATSAPP_TOKEN.md')
        self.stdout.write('🎉 Demo complete!')