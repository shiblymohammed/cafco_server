from rest_framework import serializers
from .models import QuoteRequest
from products.serializers import ProductListSerializer

class QuoteRequestSerializer(serializers.ModelSerializer):
    product_detail = ProductListSerializer(source='product', read_only=True)
    
    class Meta:
        model = QuoteRequest
        fields = [
            'id', 'product', 'product_detail', 'name', 'email', 'phone',
            'address', 'city', 'state', 'zip_code', 'message', 'quantity',
            'status', 'created_at'
        ]
        read_only_fields = ['id', 'status', 'created_at']

class QuoteRequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuoteRequest
        fields = [
            'product', 'name', 'email', 'phone', 'address', 'city', 
            'state', 'zip_code', 'message', 'quantity'
        ]