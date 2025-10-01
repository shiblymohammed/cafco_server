#!/usr/bin/env python3
"""
WhatsApp API Test Script
Tests sending a message using the credentials from .env file
"""

import os
import requests
import json
from datetime import datetime

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

def test_whatsapp_message():
    """Test sending a WhatsApp message"""
    
    # Get credentials from environment
    access_token = os.getenv('WHATSAPP_ACCESS_TOKEN')
    phone_number_id = os.getenv('WHATSAPP_PHONE_NUMBER_ID')
    admin_phone = os.getenv('ADMIN_PHONE_NUMBER')
    
    print("🔧 WhatsApp API Test")
    print("=" * 50)
    print(f"Phone Number ID: {phone_number_id}")
    print(f"Admin Phone: {admin_phone}")
    print(f"Access Token: {access_token[:20]}..." if access_token else "No token found")
    print()
    
    if not all([access_token, phone_number_id, admin_phone]):
        print("❌ Missing WhatsApp credentials in .env file")
        return False
    
    # WhatsApp API endpoint
    url = f"https://graph.facebook.com/v21.0/{phone_number_id}/messages"
    
    # Headers
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }
    
    # Clean phone number (remove spaces, dashes, etc.)
    clean_phone = ''.join(filter(str.isdigit, admin_phone.replace('+', '')))
    
    # Test message payload
    payload = {
        "messaging_product": "whatsapp",
        "to": clean_phone,
        "type": "text",
        "text": {
            "body": f"🧪 WhatsApp API Test Message\n\nTime: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\nThis is a test message from your Furniture Business application. If you receive this, the WhatsApp integration is working perfectly! ✅"
        }
    }
    
    print("📤 Sending test message...")
    print(f"To: {admin_phone} (cleaned: {clean_phone})")
    print()
    
    try:
        # Send the message
        response = requests.post(url, headers=headers, json=payload)
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        print()
        
        if response.status_code == 200:
            result = response.json()
            print("✅ SUCCESS! Message sent successfully")
            print(f"Message ID: {result.get('messages', [{}])[0].get('id', 'N/A')}")
            print(f"WhatsApp ID: {result.get('messages', [{}])[0].get('wa_id', 'N/A')}")
            print()
            print("📱 Check your WhatsApp for the test message!")
            return True
        else:
            error_data = response.json()
            print("❌ FAILED to send message")
            print(f"Error: {error_data}")
            
            # Common error explanations
            if response.status_code == 401:
                print("\n💡 This is likely an authentication error. Check your access token.")
            elif response.status_code == 400:
                print("\n💡 This might be a phone number format issue or invalid request.")
            elif response.status_code == 403:
                print("\n💡 This could be a permissions issue or phone number not verified.")
            
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        return False
    except json.JSONDecodeError as e:
        print(f"❌ JSON decode error: {e}")
        print(f"Raw response: {response.text}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = test_whatsapp_message()
    print("\n" + "=" * 50)
    if success:
        print("🎉 WhatsApp API is working correctly!")
    else:
        print("🔧 WhatsApp API needs configuration or troubleshooting.")