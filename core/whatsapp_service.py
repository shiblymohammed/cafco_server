import requests
import json
from django.conf import settings
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class WhatsAppService:
    """
    WhatsApp Business API Service for sending messages
    """
    
    def __init__(self):
        self.access_token = settings.WHATSAPP_ACCESS_TOKEN
        self.phone_number_id = settings.WHATSAPP_PHONE_NUMBER_ID
        self.base_url = f"https://graph.facebook.com/v18.0/{self.phone_number_id}/messages"
        self.admin_phone = settings.ADMIN_PHONE_NUMBER
        
    def send_message(self, to_phone: str, message: str) -> Dict[str, Any]:
        """
        Send a simple text message
        """
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            "messaging_product": "whatsapp",
            "to": to_phone,
            "type": "text",
            "text": {
                "body": message
            }
        }
        
        try:
            response = requests.post(self.base_url, headers=headers, json=payload)
            response.raise_for_status()
            return {"success": True, "data": response.json()}
        except requests.exceptions.RequestException as e:
            logger.error(f"WhatsApp API error: {e}")
            error_details = str(e)
            try:
                # Try to get more detailed error info
                if hasattr(e, 'response') and e.response is not None:
                    error_json = e.response.json()
                    error_details = f"{e} - Details: {error_json}"
            except:
                pass
            return {"success": False, "error": error_details}
    
    def send_image_message(self, to_phone: str, image_url: str, caption: str = "") -> Dict[str, Any]:
        """
        Send an image message with optional caption
        """
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            "messaging_product": "whatsapp",
            "to": to_phone,
            "type": "image",
            "image": {
                "link": image_url
            }
        }
        
        if caption:
            payload["image"]["caption"] = caption
        
        try:
            response = requests.post(self.base_url, headers=headers, json=payload)
            response.raise_for_status()
            return {"success": True, "data": response.json()}
        except requests.exceptions.RequestException as e:
            logger.error(f"WhatsApp image API error: {e}")
            error_details = str(e)
            try:
                if hasattr(e, 'response') and e.response is not None:
                    error_json = e.response.json()
                    error_details = f"{e} - Details: {error_json}"
            except:
                pass
            return {"success": False, "error": error_details}
    
    def send_template_message(self, to_phone: str, template_name: str, parameters: list = None) -> Dict[str, Any]:
        """
        Send a template message (for business use)
        """
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            "messaging_product": "whatsapp",
            "to": to_phone,
            "type": "template",
            "template": {
                "name": template_name,
                "language": {
                    "code": "en"
                }
            }
        }
        
        if parameters:
            payload["template"]["components"] = [
                {
                    "type": "body",
                    "parameters": [{"type": "text", "text": param} for param in parameters]
                }
            ]
        
        try:
            response = requests.post(self.base_url, headers=headers, json=payload)
            response.raise_for_status()
            return {"success": True, "data": response.json()}
        except requests.exceptions.RequestException as e:
            logger.error(f"WhatsApp template message error: {e}")
            return {"success": False, "error": str(e)}
    
    def send_quote_notification(self, quote_request) -> Dict[str, Any]:
        """
        Send quote request notification to customer with ALL product images in bulk
        """
        # Get all product image URLs
        product_image_urls = self.get_all_product_image_urls(quote_request.product)
        
        # Create one comprehensive message for all images
        comprehensive_message = f"""
🏠 *Furniture Quote Request Received*

Hello {quote_request.name}!

Thank you for your interest in our *{quote_request.product.name}*.

*📋 Your Request Details:*
📦 Product: {quote_request.product.name}
💰 Price: ₹{quote_request.product.price:,}
📊 Quantity: {quote_request.quantity}
📍 Location: {quote_request.city}, {quote_request.state}

*📏 Product Specifications:*
• Dimensions: {getattr(quote_request.product, 'dimensions', 'Contact us for details')}
• Materials: {getattr(quote_request.product, 'materials', 'Premium quality materials')}
• Category: {quote_request.product.category.name}
• Rating: {quote_request.product.rating}⭐ ({quote_request.product.review_count} reviews)

*📸 Product Gallery:*
We're sending you {len(product_image_urls)} high-quality images showing different angles and details of this beautiful furniture piece.

*💼 What's Next:*
1. 📞 Our sales team will call you within 2 hours
2. 💰 We'll provide detailed pricing with any applicable discounts
3. 🚚 Discuss delivery options and timeline
4. 🎨 Explore customization possibilities

*💬 Your Message:*
"{quote_request.message or 'No additional message provided'}"

*🎯 Why Choose Us:*
• ✅ Premium quality furniture
• ✅ Competitive pricing
• ✅ Expert consultation
• ✅ Reliable delivery
• ✅ After-sales support

Thank you for choosing our furniture store! We're excited to help you create your dream space.

Best regards,
*FurniCraft Team* ✨

_Quote ID: #{quote_request.id}_
        """.strip()
        
        # Send all images to customer with one comprehensive message
        customer_result = self.send_multiple_images_bulk(
            quote_request.phone,
            product_image_urls,
            comprehensive_message
        )
        
        # Admin notification - concise but complete
        admin_message = f"""
🔔 *New Quote Request #{quote_request.id}*

*👤 Customer:*
Name: {quote_request.name}
📧 {quote_request.email}
📱 {quote_request.phone}
📍 {quote_request.address}, {quote_request.city}, {quote_request.state} - {quote_request.zip_code}

*📦 Product:*
{quote_request.product.name}
💰 ₹{quote_request.product.price:,} x {quote_request.quantity}
💵 Total Value: ₹{quote_request.product.price * quote_request.quantity:,}

*💬 Customer Message:*
"{quote_request.message or 'No message'}"

*⚡ Action Required:*
Contact customer within 2 hours

📸 {len(product_image_urls)} product images sent to customer
        """.strip()
        
        # Send first image to admin with detailed message
        if product_image_urls:
            admin_result = self.send_image_message(
                self.admin_phone,
                product_image_urls[0],
                admin_message
            )
        else:
            admin_result = self.send_message(self.admin_phone, admin_message)
        
        return {
            "customer_notification": customer_result,
            "admin_notification": admin_result
        }
    
    def send_quote_follow_up(self, quote_request, custom_message: str = None) -> Dict[str, Any]:
        """
        Send follow-up message for quote
        """
        if custom_message:
            message = custom_message
        else:
            message = f"""
Hello {quote_request.name}!

This is a follow-up regarding your quote request for {quote_request.product.name}.

Our team is preparing your customized quote. If you have any questions or would like to discuss your requirements, please feel free to reply to this message.

We appreciate your interest in our furniture!

Best regards,
FurniCraft Team
            """.strip()
        
        return self.send_message(quote_request.phone, message)
    
    def format_phone_number(self, phone: str) -> str:
        """
        Format phone number for WhatsApp API (remove + and spaces)
        """
        # Remove all non-digit characters
        phone = ''.join(filter(str.isdigit, phone))
        
        # Add country code if not present (assuming India +91)
        if not phone.startswith(('91', '1')) and len(phone) == 10:
            phone = '91' + phone
        
        return phone
    
    def validate_phone_number(self, phone: str) -> bool:
        """
        Validate phone number format
        """
        formatted_phone = self.format_phone_number(phone)
        # Support multiple country codes
        # Indian phone numbers: 91 + 10 digits = 12 total
        # US phone numbers: 1 + 10 digits = 11 total
        if formatted_phone.startswith('91') and len(formatted_phone) == 12:
            return True
        elif formatted_phone.startswith('1') and len(formatted_phone) == 11:
            return True
        else:
            # For other countries, just check if it's a reasonable length
            return 10 <= len(formatted_phone) <= 15
    
    def get_product_image_url(self, product) -> Optional[str]:
        """
        Get the primary product image URL for WhatsApp
        """
        try:
            # Try to get primary image first
            primary_image = product.images.filter(is_primary=True).first()
            if primary_image and primary_image.image:
                # Build full URL
                if hasattr(primary_image.image, 'url'):
                    base_url = getattr(settings, 'SITE_URL', 'http://127.0.0.1:8000')
                    return f"{base_url.rstrip('/')}{primary_image.image.url}"
            
            # Fallback to first available image
            first_image = product.images.first()
            if first_image and first_image.image:
                if hasattr(first_image.image, 'url'):
                    base_url = getattr(settings, 'SITE_URL', 'http://127.0.0.1:8000')
                    return f"{base_url.rstrip('/')}{first_image.image.url}"
            
            # If no product images, try to use a placeholder or default image
            return self.get_default_product_image()
            
        except Exception as e:
            logger.error(f"Error getting product image URL: {e}")
            return self.get_default_product_image()
    
    def get_all_product_image_urls(self, product) -> list:
        """
        Get all product image URLs for WhatsApp
        """
        image_urls = []
        
        try:
            # Get all product images, ordered by primary first
            images = product.images.all().order_by('-is_primary', 'id')
            
            for image in images:
                if image.image and hasattr(image.image, 'url'):
                    base_url = getattr(settings, 'SITE_URL', 'http://127.0.0.1:8000')
                    full_url = f"{base_url.rstrip('/')}{image.image.url}"
                    image_urls.append(full_url)
            
            # If no product images, use default images
            if not image_urls:
                default_images = self.get_default_product_images()
                image_urls.extend(default_images)
            
            return image_urls
            
        except Exception as e:
            logger.error(f"Error getting all product image URLs: {e}")
            return self.get_default_product_images()
    
    def send_multiple_images_bulk(self, to_phone: str, image_urls: list, main_caption: str = "") -> Dict[str, Any]:
        """
        Send multiple images to WhatsApp in bulk with one main description
        """
        results = []
        
        # Send first image with the main detailed caption
        if image_urls:
            first_result = self.send_image_message(to_phone, image_urls[0], main_caption)
            results.append({
                'image_url': image_urls[0],
                'caption': main_caption,
                'result': first_result,
                'type': 'main'
            })
            
            # Send remaining images without captions (just images)
            import time
            for i, image_url in enumerate(image_urls[1:], 1):
                time.sleep(0.5)  # Small delay to ensure proper order
                
                result = self.send_image_message(to_phone, image_url, "")
                results.append({
                    'image_url': image_url,
                    'caption': "",
                    'result': result,
                    'type': 'additional'
                })
        
        # Return summary
        successful = sum(1 for r in results if r['result'].get('success', False))
        total = len(results)
        
        return {
            'success': successful > 0,
            'total_sent': successful,
            'total_attempted': total,
            'results': results,
            'message_ids': [r['result'].get('data', {}).get('messages', [{}])[0].get('id', 'N/A') 
                          for r in results if r['result'].get('success', False)]
        }
    
    def send_multiple_images(self, to_phone: str, image_urls: list, captions: list = None) -> Dict[str, Any]:
        """
        Send multiple images to WhatsApp (legacy method - kept for compatibility)
        """
        # Use the new bulk method with first caption as main caption
        main_caption = captions[0] if captions else ""
        return self.send_multiple_images_bulk(to_phone, image_urls, main_caption)
    
    def get_default_product_image(self) -> Optional[str]:
        """
        Get default product image URL when no product image is available
        """
        default_images = self.get_default_product_images()
        return default_images[0] if default_images else None
    
    def get_default_product_images(self) -> list:
        """
        Get multiple default product images for different furniture categories
        """
        return [
            "https://images.unsplash.com/photo-1586023492125-27b2c045efd7?w=800&h=600&fit=crop&crop=center",  # Modern sofa
            "https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=800&h=600&fit=crop&crop=center",   # Living room setup
            "https://images.unsplash.com/photo-1567538096630-e0c55bd6374c?w=800&h=600&fit=crop&crop=center",  # Furniture showroom
            "https://images.unsplash.com/photo-1586023492125-27b2c045efd7?w=800&h=600&fit=crop&crop=faces",   # Sofa detail
            "https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=800&h=600&fit=crop&crop=edges",    # Room angle
        ]