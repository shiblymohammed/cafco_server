from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.conf import settings
from core.whatsapp_service import WhatsAppService

@api_view(['GET'])
@permission_classes([AllowAny])
def whatsapp_status(request):
    """
    Check WhatsApp integration status
    """
    try:
        whatsapp_service = WhatsAppService()
        
        # Check if WhatsApp is configured
        is_configured = (
            whatsapp_service.access_token and 
            whatsapp_service.access_token != 'your-whatsapp-token' and
            whatsapp_service.phone_number_id and 
            whatsapp_service.phone_number_id != 'your-phone-number-id'
        )
        
        return Response({
            'whatsapp_enabled': is_configured,
            'phone_number_id': whatsapp_service.phone_number_id if is_configured else None,
            'admin_phone': whatsapp_service.admin_phone if is_configured else None,
            'status': 'configured' if is_configured else 'not_configured'
        })
        
    except Exception as e:
        return Response({
            'whatsapp_enabled': False,
            'error': str(e),
            'status': 'error'
        })