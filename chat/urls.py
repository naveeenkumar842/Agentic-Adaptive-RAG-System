# chat/urls.py

from django.urls import path
from .views import ChatAPIView, HealthAPIView
from . import views
urlpatterns = [
    path('chat/', ChatAPIView.as_view(), name='chat'),
    path('health/', HealthAPIView.as_view(), name='health'),

    path('search/database/', views.database_search, name='database_search'),
]