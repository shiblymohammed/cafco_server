from django.urls import path
from . import views, webhooks, status_views

urlpatterns = [
    path('', views.QuoteRequestCreate.as_view(), name='quote-create'),
    path('webhooks/whatsapp/', webhooks.whatsapp_webhook, name='whatsapp-webhook'),
    path('status/whatsapp/', status_views.whatsapp_status, name='whatsapp-status'),
]