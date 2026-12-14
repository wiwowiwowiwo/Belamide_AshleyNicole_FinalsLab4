from django.urls import path
from . import views

urlpatterns = [
    path('api/status/', views.status, name='status'),
    path('dashboard/', views.dashboard, name='dashboard'),
]