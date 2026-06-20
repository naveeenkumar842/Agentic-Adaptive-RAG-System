# services/db_search.py

from django.db import connection
from django.contrib.postgres.search import SearchQuery, SearchVector
from pgvector.django import CosineDistance
from .embedding import embedding_service
from chat.models import Customer, Product
import logging

logger = logging.getLogger(__name__)

class DatabaseSearch:
    """Search PostgreSQL using semantic + keyword search"""
    
    def __init__(self):
        self.embedding_service = embedding_service
    
    def search_customers(self, query, top_k=5):
        """Search customers using semantic vector search"""
        try:
            # 1. Convert query to embedding
            query_embedding = self.embedding_service.embed(query)
            
            if not query_embedding:
                return []
            
            # 2. Find similar customers using cosine distance
            results = Customer.objects.annotate(
                distance=CosineDistance('embedding', query_embedding)
            ).filter(
                embedding__isnull=False  # Only customers with embeddings
            ).order_by(
                'distance'
            )[:top_k]
            
            # 3. Format results
            formatted_results = []
            for customer in results:
                formatted_results.append({
                    'id': customer.customer_id,
                    'name': customer.name,
                    'email': customer.email,
                    'city': customer.city,
                    'state': customer.state,
                    'country': customer.country,
                    'distance': customer.distance if hasattr(customer, 'distance') else None,
                    'source': 'customer_database'
                })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Customer search error: {e}")
            return []
    
    def search_products(self, query, top_k=5):
        """Search products using semantic search"""
        try:
            query_embedding = self.embedding_service.embed(query)
            
            if not query_embedding:
                return []
            
            results = Product.objects.annotate(
                distance=CosineDistance('embedding', query_embedding)
            ).filter(
                embedding__isnull=False
            ).order_by(
                'distance'
            )[:top_k]
            
            formatted_results = []
            for product in results:
                formatted_results.append({
                    'id': product.product_id,
                    'name': product.name,
                    'description': product.description,
                    'category': product.category,
                    'price': float(product.price),
                    'stock_quantity': product.stock_quantity,
                    'distance': product.distance if hasattr(product, 'distance') else None,
                    'source': 'product_database'
                })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Product search error: {e}")
            return []
    
    def hybrid_search(self, query, top_k=5):
        """Combined search across all database tables"""
        
        # Search both tables
        customers = self.search_customers(query, top_k=3)
        products = self.search_products(query, top_k=3)
        
        # Combine and sort by relevance
        combined = customers + products
        combined.sort(key=lambda x: x.get('distance', 1.0))
        
        # Limit to top_k
        return combined[:top_k]
    
    def get_database_context(self, query, top_k=3):
        """Get a context string from database results"""
        
        results = self.hybrid_search(query, top_k=top_k)
        
        if not results:
            return "", []
        
        # Build a context string
        context_parts = []
        sources = []
        
        for result in results:
            if result['source'] == 'customer_database':
                context_parts.append(
                    f"Customer: {result['name']}, Email: {result['email']}, "
                    f"Location: {result['city']}, {result['state']}, {result['country']}"
                )
                sources.append({
                    'table': 'customers',
                    'id': result['id'],
                    'name': result['name']
                })
            
            elif result['source'] == 'product_database':
                context_parts.append(
                    f"Product: {result['name']} ({result['category']}), "
                    f"Price: ₹{result['price']}, Stock: {result['stock_quantity']}, "
                    f"Description: {result['description']}"
                )
                sources.append({
                    'table': 'products',
                    'id': result['id'],
                    'name': result['name']
                })
        
        context = "\n\n".join(context_parts)
        return context, sources

# Global instance
db_search = DatabaseSearch()