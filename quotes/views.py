from rest_framework import generics, status
from rest_framework.response import Response
from .models import QuoteRequest
from .serializers import QuoteRequestSerializer, QuoteRequestCreateSerializer
from core.whatsapp_service import WhatsAppService
import logging

logger = logging.getLogger(__name__)

class QuoteRequestCreate(generics.CreateAPIView):
    queryset = QuoteRequest.objects.all()
    serializer_class = QuoteRequestCreateSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Save the quote request
        quote_request = serializer.save()
        
        # Send WhatsApp notifications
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
                
                logger.info(f"WhatsApp notifications sent for quote {quote_request.id}: {notification_result}")
            else:
                logger.warning(f"Invalid phone number for quote {quote_request.id}: {quote_request.phone}")
                
        except Exception as e:
            # Log the error but don't fail the request
            logger.error(f"Failed to send WhatsApp notifications for quote {quote_request.id}: {e}")
        
        # Return the created object with full details
        response_serializer = QuoteRequestSerializer(quote_request)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)