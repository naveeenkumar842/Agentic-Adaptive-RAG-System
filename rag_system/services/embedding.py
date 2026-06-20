# services/embedding.py

from sentence_transformers import SentenceTransformer
from django.conf import settings
import logging

# Set up logging (prints info to console)
logger = logging.getLogger(__name__)

class EmbeddingService:
    """Converts text to vector embeddings (lists of numbers)"""
    
    # Class variables (shared across all instances)
    _instance = None
    _model = None
    
    def __new__(cls):
        """Singleton pattern: only one instance ever exists"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    @property
    def model(self):
        """Lazy load the model (only loads when first used)"""
        if self._model is None:
            logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
            # Load the model from HuggingFace
            self._model = SentenceTransformer(settings.EMBEDDING_MODEL)
            logger.info("✅ Embedding model loaded")
        return self._model
    
    def embed(self, text):
        """Convert a single text to a vector (list of 384 numbers)"""
        if not text or not text.strip():
            return []  # Return empty list if text is empty
        
        # Encode = convert to numbers
        return self.model.encode(text).tolist()
    
    def embed_batch(self, texts):
        """Convert multiple texts at once (faster)"""
        if not texts:
            return []
        return self.model.encode(texts).tolist()

# Create a single global instance (use this everywhere)
embedding_service = EmbeddingService()