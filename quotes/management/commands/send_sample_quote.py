from django.core.management.base import BaseCommand
from products.models import Product
from quotes.models import QuoteRequest
from core.whatsapp_service import WhatsAppService

class Command(BaseCommand):
    help = 'Send a sample quote notification to test the complete system'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--customer-phone',
            type=str,
            default='+918590313639',
            help='Customer phone number',
        )
        parser.add_argument(
            '--admin-phone',
            type=str,
            default='+918590313639',
            help='Admin phone number (where you want to receive notifications)',
        )
    
    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('📱 Sending Sample Furniture Quote Messages')
        )
        self.stdout.write('=' * 60)
        
        # Get product
        products = Product.objects.all()
        if not products.exists():
            self.stdout.write(
                self.style.ERROR('❌ No products found. Run: python manage.py seed_data')
            )
            return
        
        product = products.first()
        customer_phone = options['customer_phone']
        admin_phone = options['admin_phone']
        
        self.stdout.write(f'📦 Product: {product.name}')
        self.stdout.write(f'💰 Price: ₹{product.price:,}')
        self.stdout.write(f'📱 Customer: {customer_phone}')
        self.stdout.write(f'👨‍💼 Admin: {admin_phone}')
        
        whatsapp_service = WhatsAppService()
        
        # Send customer confirmation
        customer_message = f"""🏠 *FurniCraft Quote Confirmation*

Hello! 👋

Thank you for your interest in our *{product.name}*.

*Quote Details:*
📦 Product: {product.name}
💰 Price: ₹{product.price:,}
📊 Quantity: 1
🏷️ Category: {product.category.name}

*What's Next:*
✅ Our team will call you within 24 hours
✅ We'll provide customized pricing
✅ Free delivery consultation
✅ Installation support available

*Why Choose FurniCraft?*
🚚 Free delivery on orders above ₹5,000
🔒 Secure payment options
⭐ 30-day quality guarantee

Thank you for choosing FurniCraft!

Best regards,
The FurniCraft Team 🏠"""

        self.stdout.write(f'\n📤 Sending customer confirmation...')
        customer_result = whatsapp_service.send_message(customer_phone, customer_message)
        
        if customer_result['success']:
            self.stdout.write(
                self.style.SUCCESS('✅ Customer message sent!')
            )
            msg_id = customer_result.get('data', {}).get('messages', [{}])[0].get('id', 'N/A')
            self.stdout.write(f'   Message ID: {msg_id}')
        else:
            self.stdout.write(
                self.style.ERROR(f'❌ Customer message failed: {customer_result["error"]}')
            )
        
        # Send admin notification
        admin_message = f"""🔔 *New Quote Request Alert*

*Customer Information:*
👤 Name: Potential Customer
📧 Email: customer@example.com
📱 Phone: {customer_phone}
📍 Location: Mumbai, Maharashtra

*Product Interest:*
📦 {product.name}
💰 Listed Price: ₹{product.price:,}
🏷️ Category: {product.category.name}
📊 Quantity: 1

*Estimated Value:* ₹{product.price:,}

*Action Required:*
📞 Contact customer within 24 hours
💬 Provide customized quote
🚚 Discuss delivery options

*Customer Message:*
"I'm interested in this furniture piece for my home. Please provide a detailed quote with delivery charges."

*Quote System Status:* ✅ Active
*Notification Time:* Just now

---
FurniCraft Admin System 🏠"""

        self.stdout.write(f'\n📤 Sending admin notification...')
        admin_result = whatsapp_service.send_message(admin_phone, admin_message)
        
        if admin_result['success']:
            self.stdout.write(
                self.style.SUCCESS('✅ Admin message sent!')
            )
            msg_id = admin_result.get('data', {}).get('messages', [{}])[0].get('id', 'N/A')
            self.stdout.write(f'   Message ID: {msg_id}')
        else:
            self.stdout.write(
                self.style.ERROR(f'❌ Admin message failed: {admin_result["error"]}')
            )
        
        self.stdout.write(f'\n' + '=' * 60)
        self.stdout.write(f'📱 Check Your WhatsApp Now!')
        self.stdout.write(f'You should receive 2 messages on {customer_phone}:')
        self.stdout.write(f'1. Customer confirmation message')
        self.stdout.write(f'2. Admin notification message')
        
        self.stdout.write(f'\n🎉 Sample Quote Messages Sent!')
        self.stdout.write(f'This demonstrates how your furniture business will work:')
        self.stdout.write(f'• Customers get professional confirmations')
        self.stdout.write(f'• You get detailed quote alerts')
        self.stdout.write(f'• All automatic when quotes are submitted!')