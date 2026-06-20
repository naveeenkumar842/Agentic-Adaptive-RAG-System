# services/rag_engine.py

import chromadb
from chromadb.utils import embedding_functions
from django.conf import settings
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class RAGEngine:
    """Handles all vector search operations"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Set up ChromaDB connection"""
        
        # 1. Create embedding function using same model
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=settings.EMBEDDING_MODEL
        )
        
        # 2. Create directory if it doesn't exist
        Path(settings.CHROMA_PERSIST_DIR).mkdir(parents=True, exist_ok=True)
        
        # 3. Connect to ChromaDB
        self.client = chromadb.PersistentClient(
            path=str(settings.CHROMA_PERSIST_DIR)
        )
        
        # 4. Get or create collection (like a table)
        self.collection = self.client.get_or_create_collection(
            name=settings.COLLECTION_NAME,
            embedding_function=self.embedding_fn,
            metadata={"hnsw:space": "cosine"}  # Similarity metric
        )
        
        logger.info(f"✅ ChromaDB initialized with {self.collection.count()} documents")
    
    def add_documents(self, documents, metadatas=None, ids=None):
        """Add documents to the vector store"""
        
        if not documents:
            return
        
        # Generate unique IDs if not provided
        if ids is None:
            import uuid
            ids = [str(uuid.uuid4()) for _ in documents]
        
        # Empty metadata if not provided
        if metadatas is None:
            metadatas = [{} for _ in documents]
        
        # Add to ChromaDB
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        
        logger.info(f"✅ Added {len(documents)} documents to ChromaDB")
        return ids
    
    def search(self, query, top_k=5):
        """Search for similar documents"""
        
        if not query or not query.strip():
            return []
        
        # Query ChromaDB
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k,
            include=['documents', 'metadatas', 'distances']
        )
        
        # Format results nicely
        formatted_results = []
        if results['documents'] and len(results['documents']) > 0:
            for i in range(len(results['documents'][0])):
                formatted_results.append({
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                    'score': 1 - results['distances'][0][i] if results['distances'] else 1.0
                })
        
        return formatted_results
    
    def count(self):
        """Number of documents in the store"""
        return self.collection.count()

# Global instance
rag_engine = RAGEngine()