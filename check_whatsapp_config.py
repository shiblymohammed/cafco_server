#!/usr/bin/env python3
"""
WhatsApp API Configuration Checker
Checks the current WhatsApp Business API setup and provides guidance
"""

import os
import requests
import json
from dotenv import load_dotenv
load_dotenv()

def check_whatsapp_config():
    """Check WhatsApp Business API configuration"""
    
    access_token = os.getenv('WHATSAPP_ACCESS_TOKEN')
    phone_number_id = os.getenv('WHATSAPP_PHONE_NUMBER_ID')
    
    print("🔍 WhatsApp Business API Configuration Check")
    print("=" * 60)
    
    if not access_token or not phone_number_id:
        print("❌ Missing credentials in .env file")
        return
    
    # Check phone number info
    url = f"https://graph.facebook.com/v23.0/{phone_number_id}"
    headers = {'Authorization': f'Bearer {access_token}'}
    
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            print("✅ Phone Number Configuration:")
            print(f"   Display Name: {data.get('display_phone_number', 'N/A')}")
            print(f"   Verified Name: {data.get('verified_name', 'N/A')}")
            print(f"   Quality Rating: {data.get('quality_rating', 'N/A')}")
            print(f"   Status: {data.get('status', 'N/A')}")
        else:
            print(f"❌ Failed to get phone number info: {response.status_code}")
            print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ Error checking phone number: {e}")
    
    print()
    
    # Check business profile
    try:
        profile_url = f"https://graph.facebook.com/v23.0/{phone_number_id}/whatsapp_business_profile"
        response = requests.get(profile_url, headers=headers)
        if response.status_code == 200:
            profile = response.json()
            print("✅ Business Profile:")
            for key, value in profile.get('data', [{}])[0].items():
                print(f"   {key}: {value}")
        else:
            print(f"⚠️  Could not fetch business profile: {response.status_code}")
    except Exception as e:
        print(f"⚠️  Error checking business profile: {e}")
    
    print()
    print("📋 SOLUTION FOR 'Recipient not in allowed list' ERROR:")
    print("=" * 60)
    print("This error occurs because your WhatsApp Business API is in DEVELOPMENT mode.")
    print()
    print("🔧 To fix this, you need to:")
    print("1. Go to Meta for Developers (developers.facebook.com)")
    print("2. Navigate to your WhatsApp Business API app")
    print("3. Go to WhatsApp > Getting Started")
    print("4. Add phone numbers to the 'Recipient phone numbers' list")
    print("5. OR request production access to send to any number")
    print()
    print("📱 ALTERNATIVE - Test with a verified number:")
    print("   Use a phone number that's already added to your Meta app")
    print("   These are typically the numbers used during app setup")
    print()
    print("🚀 For production use:")
    print("   Submit your app for review to send messages to any phone number")

if __name__ == "__main__":
    check_whatsapp_config()