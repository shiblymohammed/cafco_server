from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.http import HttpResponseRedirect
from django.contrib import messages
from .models import QuoteRequest
from core.whatsapp_service import WhatsAppService

@admin.register(QuoteRequest)
class QuoteRequestAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'name', 'product', 'phone', 'city', 'quantity', 
        'status', 'created_at', 'whatsapp_actions'
    ]
    list_filter = ['status', 'created_at', 'product__category']
    search_fields = ['name', 'email', 'phone', 'product__name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Customer Information', {
            'fields': ('name', 'email', 'phone')
        }),
        ('Product Details', {
            'fields': ('product', 'quantity')
        }),
        ('Address', {
            'fields': ('address', 'city', 'state', 'zip_code')
        }),
        ('Request Details', {
            'fields': ('message', 'status')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['send_follow_up_message', 'mark_as_contacted', 'mark_as_completed']
    
    def whatsapp_actions(self, obj):
        """Display WhatsApp action buttons"""
        return format_html(
            '<a class="button" href="{}">Send Follow-up</a>',
            reverse('admin:send_whatsapp_followup', args=[obj.pk])
        )
    whatsapp_actions.short_description = 'WhatsApp Actions'
    
    def send_follow_up_message(self, request, queryset):
        """Send follow-up WhatsApp message to selected quotes"""
        whatsapp_service = WhatsAppService()
        success_count = 0
        error_count = 0
        
        for quote in queryset:
            try:
                result = whatsapp_service.send_quote_follow_up(quote)
                if result['success']:
                    success_count += 1
                else:
                    error_count += 1
            except Exception as e:
                error_count += 1
        
        if success_count > 0:
            messages.success(request, f'Successfully sent {success_count} follow-up messages.')
        if error_count > 0:
            messages.error(request, f'Failed to send {error_count} messages.')
    
    send_follow_up_message.short_description = "Send WhatsApp follow-up messages"
    
    def mark_as_contacted(self, request, queryset):
        """Mark selected quotes as contacted"""
        updated = queryset.update(status='contacted')
        messages.success(request, f'Marked {updated} quotes as contacted.')
    
    mark_as_contacted.short_description = "Mark as contacted"
    
    def mark_as_completed(self, request, queryset):
        """Mark selected quotes as completed"""
        updated = queryset.update(status='completed')
        messages.success(request, f'Marked {updated} quotes as completed.')
    
    mark_as_completed.short_description = "Mark as completed"
    
    def get_urls(self):
        from django.urls import path
        urls = super().get_urls()
        custom_urls = [
            path(
                '<int:quote_id>/send-whatsapp-followup/',
                self.admin_site.admin_view(self.send_whatsapp_followup),
                name='send_whatsapp_followup',
            ),
        ]
        return custom_urls + urls
    
    def send_whatsapp_followup(self, request, quote_id):
        """Send WhatsApp follow-up for a specific quote"""
        try:
            quote = QuoteRequest.objects.get(pk=quote_id)
            whatsapp_service = WhatsAppService()
            
            result = whatsapp_service.send_quote_follow_up(quote)
            
            if result['success']:
                messages.success(request, f'Follow-up message sent to {quote.name}')
            else:
                messages.error(request, f'Failed to send message: {result["error"]}')
                
        except QuoteRequest.DoesNotExist:
            messages.error(request, 'Quote request not found.')
        except Exception as e:
            messages.error(request, f'Error sending message: {str(e)}')
        
        return HttpResponseRedirect(reverse('admin:quotes_quoterequest_changelist'))