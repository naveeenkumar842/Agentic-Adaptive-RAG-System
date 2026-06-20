from django.contrib import admin

# Register your models here.
# chat/admin.py

from django.contrib import admin
from .models import *

admin.site.register(ChatHistory)
admin.site.register(Customer)
admin.site.register(Product)