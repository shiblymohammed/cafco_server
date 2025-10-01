from django.core.management.base import BaseCommand
from django.conf import settings
import requests

class Command(BaseCommand):
    help = 'Check WhatsApp Business API configuration and available phone numbers'
    
    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('🔍 WhatsApp Configuration Check')
        )
        self.stdout.write('=' * 50)
        
        access_token = getattr(settings, 'WHATSAPP_ACCESS_TOKEN', '')
        phone_number_id = getattr(settings, 'WHATSAPP_PHONE_NUMBER_ID', '')
        
        if not access_token or access_token == 'your-whatsapp-token':
            self.stdout.write(
                self.style.ERROR('❌ Access token not configured')
            )
            return
        
        if not phone_number_id or phone_number_id == 'your-phone-number-id':
            self.stdout.write(
                self.style.ERROR('❌ Phone number ID not configured')
            )
            return
        
        self.stdout.write(f'📱 Phone Number ID: {phone_number_id}')
        self.stdout.write(f'🔑 Access Token: {"*" * 20}...{access_token[-10:]}')
        
        # Try to get phone number info
        self.stdout.write('\n🔍 Checking phone number details...')
        
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
        
        # Check if phone number exists and get details
        phone_info_url = f"https://graph.facebook.com/v18.0/{phone_number_id}"
        
        try:
            response = requests.get(phone_info_url, headers=headers)
            
            if response.status_code == 200:
                phone_data = response.json()
                self.stdout.write(
                    self.style.SUCCESS('✅ Phone number is valid and accessible')
                )
                self.stdout.write(f'Phone Number: {phone_data.get("display_phone_number", "N/A")}')
                self.stdout.write(f'Status: {phone_data.get("status", "N/A")}')
                self.stdout.write(f'Quality Rating: {phone_data.get("quality_rating", "N/A")}')
                
            else:
                error_data = response.json() if response.content else {}
                self.stdout.write(
                    self.style.ERROR(f'❌ Phone number check failed: {response.status_code}')
                )
                self.stdout.write(f'Error: {error_data.get("error", {}).get("message", "Unknown error")}')
                
                if response.status_code == 400:
                    self.stdout.write('\n💡 Common 400 error causes:')
                    self.stdout.write('   • Phone Number ID is incorrect')
                    self.stdout.write('   • Phone number belongs to different app')
                    self.stdout.write('   • Access token lacks permissions')
                
        except requests.exceptions.RequestException as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Network error: {e}')
            )
        
        # Try to get business account info
        self.stdout.write('\n🔍 Checking business account access...')
        
        # Get the business account ID from the phone number
        try:
            me_url = "https://graph.facebook.com/v18.0/me"
            me_response = requests.get(me_url, headers=headers)
            
            if me_response.status_code == 200:
                me_data = me_response.json()
                self.stdout.write(
                    self.style.SUCCESS('✅ Access token is valid')
                )
                self.stdout.write(f'App ID: {me_data.get("id", "N/A")}')
                self.stdout.write(f'App Name: {me_data.get("name", "N/A")}')
            else:
                self.stdout.write(
                    self.style.ERROR('❌ Access token validation failed')
                )
                
        except requests.exceptions.RequestException as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Token validation error: {e}')
            )
        
        self.stdout.write('\n' + '=' * 50)
        self.stdout.write('🔧 Troubleshooting Steps:')
        self.stdout.write('1. Verify Phone Number ID in Meta for Developers')
        self.stdout.write('2. Ensure Access Token is from the same app')
        self.stdout.write('3. Check WhatsApp Business API is properly set up')
        self.stdout.write('4. Try generating a new access token')
        
        self.stdout.write('\n📚 Helpful Links:')
        self.stdout.write('• Meta for Developers: https://developers.facebook.com/')
        self.stdout.write('• WhatsApp Business API Docs: https://developers.facebook.com/docs/whatsapp/')
        
        self.stdout.write('\n🧪 Next Steps:')
        self.stdout.write('1. Fix any configuration issues above')
        self.stdout.write('2. Run: python manage.py test_whatsapp --phone +15556460889')
        self.stdout.write('3. Submit a quote request to test end-to-end')