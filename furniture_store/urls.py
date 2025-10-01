from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    # path('api/auth/', include('users.urls')),  # Temporarily disabled
    path('api/products/', include('products.urls')),
    path('api/quotes/', include('quotes.urls')),
    path('auth/', include('allauth.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)