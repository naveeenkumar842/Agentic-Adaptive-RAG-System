from django.db import models
from pgvector.django import VectorField
# Create your models here.
# chat/models.py



class ChatHistory(models.Model):
    """Stores every question and answer for tracking"""
    
    # Who asked the question (optional)
    user_id = models.CharField(max_length=100, blank=True)
    
    # The user's question
    question = models.TextField()
    
    # The AI's answer
    answer = models.TextField()
    
    # Sources used (stored as JSON list)
    sources = models.JSONField(default=list)
    
    # When it was created (auto-set)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        # Show first 50 characters in admin panel
        return f"{self.question[:50]}..."
    
    class Meta:
        # Show newest first
        ordering = ['-created_at']





class Customer(models.Model):
    """Example: Customer data from PostgreSQL"""
    
    # Your existing fields
    customer_id = models.AutoField(primary_key=True)  # Auto-generated ID
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Vector embedding for semantic search
    embedding = VectorField(dimensions=384, null=True, blank=True)
    
    # For full-text search
    search_vector = models.TextField(null=True, blank=True)
    
    class Meta:
        indexes = [
            # HNSW index for fast vector search
            models.Index(fields=['embedding'], name='customer_embedding_idx'),
            # Gin index for full-text search
            models.Index(fields=['search_vector'], name='customer_search_idx'),
        ]
    
    def __str__(self):
        return self.name


class Product(models.Model):
    """Example: Product inventory data"""
    
    product_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock_quantity = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Vector embedding for semantic search
    embedding = VectorField(dimensions=384, null=True, blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['embedding'], name='product_embedding_idx'),
        ]
    
    def __str__(self):
        return self.name