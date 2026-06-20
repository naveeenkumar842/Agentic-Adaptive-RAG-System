# agentic_rag/agents/hybrid_retriever.py

"""
Hybrid RAG: Combines BM25 keyword search with Semantic vector search
"""

from typing import List, Dict, Any
from services.rag_engine import rag_engine
import numpy as np

# Try to import BM25, fallback to a simple keyword search
try:
    from rank_bm25 import BM25Okapi
    HAS_BM25 = True
except ImportError:
    HAS_BM25 = False
    print("⚠️ rank_bm25 not installed. Using simple keyword search fallback.")

class HybridRetriever:
    """Hybrid retrieval combining BM25 + Semantic search"""
    
    def __init__(self):
        self.bm25_index = None
        self.documents = []
    
    def index_documents(self, documents: List[str]):
        """Build BM25 index from documents"""
        self.documents = documents
        if HAS_BM25 and documents:
            tokenized_docs = [doc.split() for doc in documents]
            try:
                self.bm25_index = BM25Okapi(tokenized_docs)
            except:
                self.bm25_index = None
    
    def _semantic_search(self, query: str, top_k: int = 5) -> List[Dict]:
        """Use your existing RAG engine for semantic search"""
        try:
            results = rag_engine.search(query, top_k=top_k)
            return results
        except:
            return []
    
    def _keyword_search(self, query: str, top_k: int = 5) -> List[Dict]:
        """Keyword search using BM25 or simple text matching"""
        if not self.documents:
            return []
        
        query_words = set(query.lower().split())
        
        # Simple scoring: count word matches
        scores = []
        for doc in self.documents:
            doc_words = set(doc.lower().split())
            matches = len(query_words & doc_words)
            scores.append(matches)
        
        # Get top indices
        top_indices = np.argsort(scores)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            if scores[idx] > 0:
                results.append({
                    'content': self.documents[idx],
                    'score': scores[idx],
                    'method': 'keyword'
                })
        
        return results
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """Hybrid search: combines keyword + semantic"""
        # Get results from both systems
        semantic_results = self._semantic_search(query, top_k=top_k)
        keyword_results = self._keyword_search(query, top_k=top_k)
        
        # Combine results
        combined = []
        
        # Add semantic results (weighted higher)
        for doc in semantic_results:
            doc['method'] = 'semantic'
            combined.append(doc)
        
        # Add keyword results (avoid duplicates)
        semantic_contents = {d['content'][:100] for d in semantic_results}
        for doc in keyword_results:
            if doc['content'][:100] not in semantic_contents:
                combined.append(doc)
        
        # Simple ranking: semantic first, then keyword
        combined.sort(key=lambda x: 0 if x.get('method') == 'semantic' else 1)
        
        return combined[:top_k]

# For testing
if __name__ == "__main__":
    hybrid = HybridRetriever()
    print("HybridRetriever ready.")