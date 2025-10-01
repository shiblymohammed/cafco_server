from django.core.management.base import BaseCommand
from products.models import Product
from quotes.models import QuoteRequest
from core.whatsapp_service import WhatsAppService

class Command(BaseCommand):
    help = 'Test the complete quote request flow with real WhatsApp messages'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--customer-phone',
            type=str,
            default='+918590313639',
            help='Customer phone number to send confirmation to',
        )
        parser.add_argument(
            '--send-real-messages',
            action='store_true',
            help='Actually send WhatsApp messages (default: just show preview)',
        )
    
    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('🧪 Testing Complete Quote Request Flow')
        )
        self.stdout.write('=' * 60)
        
        # Check if we have products
        products = Product.objects.all()
        if not products.exists():
            self.stdout.write(
                self.style.ERROR('❌ No products found. Run: python manage.py seed_data')
            )
            return
        
        # Get first product
        product = products.first()
        customer_phone = options['customer_phone']
        
        self.stdout.write(f'\n📋 Creating Quote Request:')
        self.stdout.write(f'Product: {product.name}')
        self.stdout.write(f'Price: ₹{product.price:,}')
        self.stdout.write(f'Customer Phone: {customer_phone}')
        
        # Create a real quote request
        quote_request = QuoteRequest.objects.create(
            product=product,
            name="Test Customer",
            email="test@example.com",
            phone=customer_phone,
            address="123 Test Street",
            city="Mumbai",
            state="Maharashtra",
            zip_code="400001",
            message="I'm interested in this furniture piece. Please provide a quote.",
            quantity=1,
            status="pending"
        )
        
        self.stdout.write(f'✅ Quote Request Created: #{quote_request.id}')
        
        if options['send_real_messages']:
            self.stdout.write(f'\n📱 Sending Real WhatsApp Messages...')
            
            try:
                whatsapp_service = WhatsAppService()
                
                # Format and validate phone number
                formatted_phone = whatsapp_service.format_phone_number(quote_request.phone)
                
                if whatsapp_service.validate_phone_number(quote_request.phone):
                    # Update the quote request with formatted phone number
                    quote_request.phone = formatted_phone
                    quote_request.save()
                    
                    # Send WhatsApp notifications
                    notification_result = whatsapp_service.send_quote_notification(quote_request)
                    
                    self.stdout.write(f'\n📊 WhatsApp Results:')
                    
                    # Customer notification result
                    customer_result = notification_result.get('customer_notification', {})
                    if customer_result.get('success'):
                        self.stdout.write(
                            self.style.SUCCESS(f'✅ Customer notification sent successfully!')
                        )
                        self.stdout.write(f'   Message ID: {customer_result.get("data", {}).get("messages", [{}])[0].get("id", "N/A")}')
                    else:
                        self.stdout.write(
                            self.style.ERROR(f'❌ Customer notification failed: {customer_result.get("error", "Unknown error")}')
                        )
                    
                    # Admin notification result
                    admin_result = notification_result.get('admin_notification', {})
                    if admin_result.get('success'):
                        self.stdout.write(
                            self.style.SUCCESS(f'✅ Admin notification sent successfully!')
                        )
                        self.stdout.write(f'   Message ID: {admin_result.get("data", {}).get("messages", [{}])[0].get("id", "N/A")}')
                    else:
                        self.stdout.write(
                            self.style.ERROR(f'❌ Admin notification failed: {admin_result.get("error", "Unknown error")}')
                        )
                        
                else:
                    self.stdout.write(
                        self.style.ERROR(f'❌ Invalid phone number: {quote_request.phone}')
                    )
                    
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'❌ Error sending WhatsApp notifications: {e}')
                )
        else:
            self.stdout.write(f'\n📱 WhatsApp Messages Preview:')
            self.stdout.write(f'(Use --send-real-messages to actually send them)')
            
            whatsapp_service = WhatsAppService()
            
            # Show customer message preview
            customer_message = f"""🏠 *Furniture Quote Request Received*

Hello {quote_request.name}!

Thank you for your interest in our {quote_request.product.name}.

*Your Request Details:*
📦 Product: {quote_request.product.name}
💰 Price: ₹{quote_request.product.price:,}
📊 Quantity: {quote_request.quantity}
📍 Location: {quote_request.city}, {quote_request.state}

Our team will contact you within 24 hours with a customized quote including delivery charges and any applicable discounts.

*Next Steps:*
1. Our sales team will call you shortly
2. We'll provide detailed pricing
3. Schedule delivery if you proceed

Thank you for choosing our furniture store!

Best regards,
FurniCraft Team"""
            
            self.stdout.write(f'\n📱 Customer Message ({customer_phone}):')
            self.stdout.write('-' * 50)
            self.stdout.write(customer_message)
            
            # Show admin message preview
            admin_message = f"""🔔 *New Quote Request*

*Customer Details:*
👤 Name: {quote_request.name}
📧 Email: {quote_request.email}
📱 Phone: {quote_request.phone}
📍 Address: {quote_request.address}, {quote_request.city}, {quote_request.state} - {quote_request.zip_code}

*Product Details:*
📦 Product: {quote_request.product.name}
💰 Price: ₹{quote_request.product.price:,}
📊 Quantity: {quote_request.quantity}
💵 Total Value: ₹{quote_request.product.price * quote_request.quantity:,}

*Message:*
{quote_request.message or 'No additional message'}

*Action Required:*
Please contact the customer within 24 hours.

Quote ID: #{quote_request.id}"""
            
            admin_phone = whatsapp_service.admin_phone
            self.stdout.write(f'\n👨‍💼 Admin Message ({admin_phone}):')
            self.stdout.write('-' * 50)
            self.stdout.write(admin_message)
        
        self.stdout.write(f'\n' + '=' * 60)
        self.stdout.write(f'🎉 Quote Request Flow Test Complete!')
        self.stdout.write(f'Quote ID: #{quote_request.id}')
        self.stdout.write(f'Status: {quote_request.status}')
        
        if not options['send_real_messages']:
            self.stdout.write(f'\n🚀 To send real WhatsApp messages:')
            self.stdout.write(f'python manage.py test_quote_flow --send-real-messages --customer-phone {customer_phone}')
        
        self.stdout.write(f'\n📊 Next Steps:')
        self.stdout.write(f'1. Check your WhatsApp for messages')
        self.stdout.write(f'2. Test the frontend quote form')
        self.stdout.write(f'3. Check Django admin for quote management')