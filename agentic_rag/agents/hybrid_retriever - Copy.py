# agentic_rag/agents/hybrid_retriever.py

"""
Hybrid RAG: Combines BM25 keyword search with Semantic vector search [citation:3]
Uses Reciprocal Rank Fusion (RRF) to merge results
"""

from typing import List, Dict, Any
from rank_bm25 import BM25Okapi
from services.rag_engine import rag_engine
from services.embedding import embedding_service
import numpy as np

class HybridRetriever:
    """
    Hybrid retrieval combining BM25 + Semantic search [citation:3]
    """
    
    def __init__(self):
        self.bm25_index = None
        self.documents = []
    
    def index_documents(self, documents: List[str]):
        """Build BM25 index from documents [citation:3]"""
        self.documents = documents
        tokenized_docs = [doc.split() for doc in documents]
        self.bm25_index = BM25Okapi(tokenized_docs)
    
    def _semantic_search(self, query: str, top_k: int = 5) -> List[Dict]:
        """Use your existing RAG engine for semantic search"""
        results = rag_engine.search(query, top_k=top_k)
        return results
    
    def _bm25_search(self, query: str, top_k: int = 5) -> List[Dict]:
        """Keyword search using BM25"""
        if self.bm25_index is None:
            return []
        
        tokenized_query = query.split()
        scores = self.bm25_index.get_scores(tokenized_query)
        
        # Get top k indices
        top_indices = np.argsort(scores)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            results.append({
                'content': self.documents[idx],
                'score': float(scores[idx]),
                'method': 'bm25'
            })
        
        return results
    
    def _reciprocal_rank_fusion(self, semantic_results: List, bm25_results: List, k: int = 60) -> List:
        """
        Reciprocal Rank Fusion (RRF) - combines rankings from multiple systems [citation:3]
        """
        scores = {}
        
        # Weight semantic results
        for rank, doc in enumerate(semantic_results):
            score = 1 / (k + rank + 1)
            doc_key = doc['content'][:100]  # Simple key
            if doc_key not in scores:
                scores[doc_key] = {'score': 0, 'content': doc['content']}
            scores[doc_key]['score'] += score
        
        # Weight BM25 results
        for rank, doc in enumerate(bm25_results):
            score = 1 / (k + rank + 1)
            doc_key = doc['content'][:100]
            if doc_key not in scores:
                scores[doc_key] = {'score': 0, 'content': doc['content']}
            scores[doc_key]['score'] += score
        
        # Sort by combined score
        sorted_results = sorted(
            scores.values(),
            key=lambda x: x['score'],
            reverse=True
        )
        
        return sorted_results
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Hybrid search: combines BM25 + Semantic using RRF [citation:3]
        """
        # Get results from both systems
        semantic_results = self._semantic_search(query, top_k=top_k)
        bm25_results = self._bm25_search(query, top_k=top_k)
        
        # Combine using RRF
        fused_results = self._reciprocal_rank_fusion(semantic_results, bm25_results)
        
        return fused_results[:top_k]

# Usage
hybrid = HybridRetriever()
# First, index your documents
hybrid.index_documents([doc['content'] for doc in rag_engine.collection.get()['documents']])
results = hybrid.search("What is the policy number for employee health insurance?")