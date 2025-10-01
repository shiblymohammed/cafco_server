from django.core.management.base import BaseCommand
from django.conf import settings
import requests

class Command(BaseCommand):
    help = 'Debug WhatsApp message delivery issues'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--phone',
            type=str,
            default='+918590313639',
            help='Phone number to debug',
        )
    
    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('🔍 WhatsApp Message Delivery Debug')
        )
        self.stdout.write('=' * 60)
        
        access_token = getattr(settings, 'WHATSAPP_ACCESS_TOKEN', '')
        phone_number_id = getattr(settings, 'WHATSAPP_PHONE_NUMBER_ID', '')
        phone = options['phone']
        
        # Format phone number
        formatted_phone = ''.join(filter(str.isdigit, phone))
        
        self.stdout.write(f'📱 Testing phone: {phone}')
        self.stdout.write(f'📱 Formatted: {formatted_phone}')
        self.stdout.write(f'🔑 Phone Number ID: {phone_number_id}')
        
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
        
        # Send a very simple test message
        payload = {
            "messaging_product": "whatsapp",
            "to": formatted_phone,
            "type": "text",
            "text": {
                "body": "Test message from FurniCraft - if you receive this, WhatsApp is working!"
            }
        }
        
        self.stdout.write(f'\n📤 Sending simple test message...')
        
        try:
            response = requests.post(
                f"https://graph.facebook.com/v18.0/{phone_number_id}/messages",
                headers=headers,
                json=payload
            )
            
            if response.status_code == 200:
                data = response.json()
                self.stdout.write(
                    self.style.SUCCESS('✅ Message sent successfully!')
                )
                self.stdout.write(f'Response: {data}')
                
                # Extract message ID and WhatsApp ID
                messages = data.get('messages', [])
                contacts = data.get('contacts', [])
                
                if messages:
                    message_id = messages[0].get('id')
                    self.stdout.write(f'📨 Message ID: {message_id}')
                
                if contacts:
                    wa_id = contacts[0].get('wa_id')
                    input_phone = contacts[0].get('input')
                    self.stdout.write(f'📱 WhatsApp ID: {wa_id}')
                    self.stdout.write(f'📱 Input Phone: {input_phone}')
                    
                    if wa_id != formatted_phone:
                        self.stdout.write(
                            self.style.WARNING(f'⚠️  WhatsApp ID differs from input phone!')
                        )
                
            else:
                error_data = response.json() if response.content else {}
                self.stdout.write(
                    self.style.ERROR(f'❌ Message failed: {response.status_code}')
                )
                self.stdout.write(f'Error: {error_data}')
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Request failed: {e}')
            )
        
        # Check message status (if we have a message ID)
        self.stdout.write(f'\n🔍 Troubleshooting Checklist:')
        self.stdout.write(f'1. ✅ Is {phone} a real WhatsApp number?')
        self.stdout.write(f'2. ✅ Is WhatsApp installed and active on that number?')
        self.stdout.write(f'3. ✅ Is the number added to your Meta app\'s allowed list?')
        self.stdout.write(f'4. ✅ Check WhatsApp on the device with {phone}')
        self.stdout.write(f'5. ✅ Check spam/blocked messages in WhatsApp')
        self.stdout.write(f'6. ✅ Try a different phone number that you control')
        
        self.stdout.write(f'\n💡 Common Issues:')
        self.stdout.write(f'• Messages may take 1-2 minutes to arrive')
        self.stdout.write(f'• Check WhatsApp Business vs regular WhatsApp')
        self.stdout.write(f'• Ensure phone number is correctly formatted')
        self.stdout.write(f'• Some numbers may not receive test messages')
        
        self.stdout.write(f'\n🧪 Alternative Test:')
        self.stdout.write(f'Try with a different phone number you control:')
        self.stdout.write(f'python manage.py debug_whatsapp --phone +your_other_number')
        
        self.stdout.write(f'\n📞 Meta Business API Status:')
        self.stdout.write(f'Check: https://developers.facebook.com/status/')
        self.stdout.write(f'Your app: https://developers.facebook.com/apps/{phone_number_id}/whatsapp-business/wa-dev-console/')