from django.core.management.base import BaseCommand
from core.whatsapp_service import WhatsAppService
from django.conf import settings

class Command(BaseCommand):
    help = 'Test WhatsApp API connection and send a test message'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--phone',
            type=str,
            help='Phone number to send test message to (with country code)',
        )
        parser.add_argument(
            '--message',
            type=str,
            default='Hello! This is a test message from FurniCraft. 🏠',
            help='Custom test message to send',
        )
    
    def handle(self, *args, **options):
        whatsapp_service = WhatsAppService()
        
        # Check if WhatsApp is configured
        if not whatsapp_service.access_token or whatsapp_service.access_token == 'your-whatsapp-token':
            self.stdout.write(
                self.style.ERROR('WhatsApp is not configured. Please set WHATSAPP_ACCESS_TOKEN in your .env file.')
            )
            return
        
        if not whatsapp_service.phone_number_id or whatsapp_service.phone_number_id == 'your-phone-number-id':
            self.stdout.write(
                self.style.ERROR('WhatsApp Phone Number ID is not configured. Please set WHATSAPP_PHONE_NUMBER_ID in your .env file.')
            )
            return
        
        # Use provided phone number or admin phone number
        phone_number = options['phone'] or whatsapp_service.admin_phone
        
        if not phone_number or phone_number == '+919876543210':
            self.stdout.write(
                self.style.ERROR('No phone number provided. Use --phone argument or set ADMIN_PHONE_NUMBER in .env file.')
            )
            return
        
        # Format phone number
        formatted_phone = whatsapp_service.format_phone_number(phone_number)
        
        if not whatsapp_service.validate_phone_number(phone_number):
            self.stdout.write(
                self.style.ERROR(f'Invalid phone number format: {phone_number}')
            )
            return
        
        self.stdout.write(f'Sending test message to: {formatted_phone}')
        self.stdout.write(f'Message: {options["message"]}')
        
        # Send test message
        result = whatsapp_service.send_message(formatted_phone, options['message'])
        
        if result['success']:
            self.stdout.write(
                self.style.SUCCESS(f'✅ Test message sent successfully!')
            )
            self.stdout.write(f'Response: {result["data"]}')
        else:
            self.stdout.write(
                self.style.ERROR(f'❌ Failed to send test message: {result["error"]}')
            )
            
            # Common error explanations
            error_msg = result["error"].lower()
            if "400" in error_msg:
                self.stdout.write('\n💡 Common causes of 400 errors:')
                self.stdout.write('   • Phone number not registered on WhatsApp')
                self.stdout.write('   • Invalid phone number format')
                self.stdout.write('   • Test phone number restrictions')
                self.stdout.write('   • Access token expired or invalid')
            elif "403" in error_msg:
                self.stdout.write('\n💡 403 Forbidden usually means:')
                self.stdout.write('   • Access token lacks required permissions')
                self.stdout.write('   • Phone number not verified for your app')
            elif "401" in error_msg:
                self.stdout.write('\n💡 401 Unauthorized means:')
                self.stdout.write('   • Invalid or expired access token')
                self.stdout.write('   • Check your WHATSAPP_ACCESS_TOKEN in .env')
            
        # Display configuration info
        self.stdout.write('\n' + '='*50)
        self.stdout.write('WhatsApp Configuration:')
        self.stdout.write(f'Phone Number ID: {whatsapp_service.phone_number_id}')
        self.stdout.write(f'Access Token: {"*" * 20}...{whatsapp_service.access_token[-10:] if len(whatsapp_service.access_token) > 10 else "Not set"}')
        self.stdout.write(f'Admin Phone: {whatsapp_service.admin_phone}')
        self.stdout.write('='*50)