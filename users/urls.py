from django.urls import path
from . import views

urlpatterns = [
    path('google/', views.google_auth, name='google-auth'),
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('me/', views.get_current_user, name='get-current-user'),
]