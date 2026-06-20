# scripts/ingest_database.py

import django
django.setup()

from services.embedding import embedding_service
from chat.models import Customer, Product
from django.db import connection
import logging

logger = logging.getLogger(__name__)

def generate_customer_embeddings():
    """Generate embeddings for all customers without them"""
    
    customers = Customer.objects.filter(embedding__isnull=True)
    count = 0
    
    for customer in customers:
        try:
            # Create text to embed
            text = f"{customer.name} {customer.email} {customer.city} {customer.state} {customer.country}"
            embedding = embedding_service.embed(text)
            
            if embedding:
                customer.embedding = embedding
                customer.save()
                count += 1
                
                if count % 100 == 0:
                    logger.info(f"Processed {count} customers")
                    
        except Exception as e:
            logger.error(f"Error processing customer {customer.id}: {e}")
    
    logger.info(f"✅ Generated embeddings for {count} customers")
    return count

def generate_product_embeddings():
    """Generate embeddings for all products"""
    
    products = Product.objects.filter(embedding__isnull=True)
    count = 0
    
    for product in products:
        try:
            text = f"{product.name} {product.description} {product.category}"
            embedding = embedding_service.embed(text)
            
            if embedding:
                product.embedding = embedding
                product.save()
                count += 1
        except Exception as e:
            logger.error(f"Error processing product {product.id}: {e}")
    
    logger.info(f"✅ Generated embeddings for {count} products")
    return count

def ingest_database():
    """Main function to ingest database data"""
    
    print("🔄 Generating embeddings for database...")
    
    # Generate embeddings
    customer_count = generate_customer_embeddings()
    product_count = generate_product_embeddings()
    
    print(f"✅ Ingested {customer_count} customers and {product_count} products")

if __name__ == "__main__":
    ingest_database()