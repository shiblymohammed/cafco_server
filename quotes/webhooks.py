import json
import logging
from django.http import HttpResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.conf import settings
import hashlib
import hmac

logger = logging.getLogger(__name__)

@csrf_exempt
@require_http_methods(["GET", "POST"])
def whatsapp_webhook(request):
    """
    WhatsApp webhook handler for receiving message status updates
    """
    
    if request.method == "GET":
        # Webhook verification
        verify_token = request.GET.get('hub.verify_token')
        challenge = request.GET.get('hub.challenge')
        
        if verify_token == getattr(settings, 'WHATSAPP_WEBHOOK_VERIFY_TOKEN', ''):
            return HttpResponse(challenge)
        else:
            return HttpResponseBadRequest('Invalid verify token')
    
    elif request.method == "POST":
        # Handle incoming webhook data
        try:
            # Verify webhook signature (recommended for production)
            signature = request.headers.get('X-Hub-Signature-256', '')
            if signature and hasattr(settings, 'WHATSAPP_WEBHOOK_SECRET'):
                expected_signature = hmac.new(
                    settings.WHATSAPP_WEBHOOK_SECRET.encode(),
                    request.body,
                    hashlib.sha256
                ).hexdigest()
                
                if not hmac.compare_digest(f"sha256={expected_signature}", signature):
                    logger.warning("Invalid webhook signature")
                    return HttpResponseBadRequest('Invalid signature')
            
            # Parse webhook data
            data = json.loads(request.body)
            
            # Process webhook events
            if 'entry' in data:
                for entry in data['entry']:
                    if 'changes' in entry:
                        for change in entry['changes']:
                            if change.get('field') == 'messages':
                                process_message_status(change.get('value', {}))
            
            logger.info(f"WhatsApp webhook processed: {data}")
            return HttpResponse('OK')
            
        except json.JSONDecodeError:
            logger.error("Invalid JSON in webhook payload")
            return HttpResponseBadRequest('Invalid JSON')
        except Exception as e:
            logger.error(f"Error processing WhatsApp webhook: {e}")
            return HttpResponseBadRequest('Processing error')

def process_message_status(value):
    """
    Process message status updates from WhatsApp
    """
    try:
        # Handle message status updates
        if 'statuses' in value:
            for status in value['statuses']:
                message_id = status.get('id')
                status_type = status.get('status')  # sent, delivered, read, failed
                timestamp = status.get('timestamp')
                
                logger.info(f"Message {message_id} status: {status_type} at {timestamp}")
                
                # You can update your database here to track message delivery
                # For example, update QuoteRequest with message status
        
        # Handle incoming messages (if you want to receive replies)
        if 'messages' in value:
            for message in value['messages']:
                from_number = message.get('from')
                message_type = message.get('type')
                timestamp = message.get('timestamp')
                
                if message_type == 'text':
                    text_body = message.get('text', {}).get('body', '')
                    logger.info(f"Received message from {from_number}: {text_body}")
                    
                    # You can process customer replies here
                    # For example, auto-respond or create support tickets
        
    except Exception as e:
        logger.error(f"Error processing message status: {e}")