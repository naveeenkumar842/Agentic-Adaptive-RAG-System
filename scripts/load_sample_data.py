import os
import sys
import django

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)

# Now set the Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rag_chatbot.settings')
django.setup()

# import django
# django.setup()

from chat.models import Customer, Product
from services.embedding import embedding_service

# Sample customers
customers_data = [
    {"name": "Rahul Sharma", "email": "rahul@company.com", "city": "Hyderabad", "state": "Telangana", "country": "India"},
    {"name": "Priya Patel", "email": "priya@company.com", "city": "Mumbai", "state": "Maharashtra", "country": "India"},
    {"name": "Amit Kumar", "email": "amit@company.com", "city": "Bangalore", "state": "Karnataka", "country": "India"},
]

for data in customers_data:
    customer = Customer.objects.create(**data)
    # Generate embedding
    text = f"{customer.name} {customer.email} {customer.city} {customer.state} {customer.country}"
    customer.embedding = embedding_service.embed(text)
    customer.save()
    print(f"✅ Added customer: {customer.name}")

# Sample products
products_data = [
    {"product_id": "P001", "name": "Laptop Pro", "description": "High-performance laptop for developers", "category": "Electronics", "price": 65000, "stock_quantity": 20},
    {"product_id": "P002", "name": "Office Chair", "description": "Ergonomic chair for comfortable work", "category": "Furniture", "price": 12000, "stock_quantity": 15},
]

for data in products_data:
    product = Product.objects.create(**data)
    text = f"{product.name} {product.description} {product.category}"
    product.embedding = embedding_service.embed(text)
    product.save()
    print(f"✅ Added product: {product.name}")