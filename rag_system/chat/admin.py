from django.contrib import admin

# Register your models here.
# chat/admin.py

from django.contrib import admin
from .models import ChatHistory

admin.site.register(ChatHistory)