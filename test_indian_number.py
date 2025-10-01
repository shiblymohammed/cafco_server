#!/usr/bin/env python3
"""
WhatsApp API Test with Indian Phone Number
Tests sending a message to +918590313639
"""

import os
import requests
import json
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

def test_indian_number():
    """Test sending WhatsApp message to Indian number"""
    
    # Get credentials from environment
    access_token = os.getenv('WHATSAPP_ACCESS_TOKEN')
    phone_number_id = os.getenv('WHATSAPP_PHONE_NUMBER_ID')
    
    # Test phone number
    test_phone = "+918590313639"
    
    print("🇮🇳 WhatsApp API Test - Indian Number")
    print("=" * 50)
    print(f"Phone Number ID: {phone_number_id}")
    print(f"Test Phone: {test_phone}")
    print(f"Access Token: {access_token[:20]}..." if access_token else "No token found")
    print()
    
    if not all([access_token, phone_number_id]):
        print("❌ Missing WhatsApp credentials in .env file")
        return False
    
    # WhatsApp API endpoint
    url = f"https://graph.facebook.com/v23.0/{phone_number_id}/messages"
    
    # Headers
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }
    
    # Clean phone number (remove + and any spaces)
    clean_phone = test_phone.replace('+', '').replace(' ', '').replace('-', '')
    
    # Test message payload
    payload = {
        "messaging_product": "whatsapp",
        "to": clean_phone,
        "type": "text",
        "text": {
            "body": f"🎉 Hello from Furniture Business!\n\nTest Message Details:\n📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n📱 To: {test_phone}\n\nThis is a test message from your furniture business WhatsApp integration. If you receive this message, the API is working perfectly! ✅\n\n🏠 Ready to help you with furniture quotes and orders!"
        }
    }
    
    print("📤 Sending test message...")
    print(f"To: {test_phone}")
    print(f"Cleaned number: {clean_phone}")
    print()
    
    try:
        # Send the message
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        
        print(f"📊 Response Status: {response.status_code}")
        print()
        
        if response.status_code == 200:
            result = response.json()
            print("✅ SUCCESS! Message sent successfully")
            print(f"📧 Message ID: {result.get('messages', [{}])[0].get('id', 'N/A')}")
            print(f"📱 WhatsApp ID: {result.get('messages', [{}])[0].get('wa_id', 'N/A')}")
            print()
            print("🎉 Check WhatsApp on +918590313639 for the test message!")
            print()
            print("📋 Full Response:")
            print(json.dumps(result, indent=2))
            return True
        else:
            try:
                error_data = response.json()
                print("❌ FAILED to send message")
                print(f"📊 Status Code: {response.status_code}")
                print(f"🔍 Error Details:")
                print(json.dumps(error_data, indent=2))
                
                # Specific error handling
                error_code = error_data.get('error', {}).get('code')
                error_message = error_data.get('error', {}).get('message', '')
                
                if error_code == 131030:
                    print("\n💡 SOLUTION: This number needs to be added to your WhatsApp Business allowed list")
                    print("   1. Go to Meta for Developers")
                    print("   2. Navigate to your WhatsApp app")
                    print("   3. Add +918590313639 to recipient phone numbers")
                elif error_code == 190:
                    print("\n💡 SOLUTION: Access token issue")
                    print("   Check if your access token is valid and has proper permissions")
                elif "phone number" in error_message.lower():
                    print("\n💡 SOLUTION: Phone number format or verification issue")
                    print("   Ensure the number is properly formatted and verified")
                
            except json.JSONDecodeError:
                print("❌ FAILED - Invalid JSON response")
                print(f"Raw response: {response.text}")
            
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Request timed out after 30 seconds")
        return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting WhatsApp API test with Indian number...")
    print()
    
    success = test_indian_number()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 WhatsApp API test SUCCESSFUL!")
        print("The message was sent to +918590313639")
    else:
        print("🔧 WhatsApp API test failed.")
        print("Check the error details above for troubleshooting.")
    
    print("\n📞 Next steps:")
    print("- If successful: Check WhatsApp on +918590313639")
    print("- If failed: Add the number to your Meta app's allowed list")
    print("- For production: Submit app for review to message any number")