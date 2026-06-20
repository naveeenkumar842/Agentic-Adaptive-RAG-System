# test_agentic.py

"""
Test the complete agentic RAG pipeline
"""

import os
from dotenv import load_dotenv
load_dotenv()

# Import all agents
from agentic_rag.agents.base_agent import AgenticRAGBase
from agentic_rag.agents.corrective_agent import CorrectiveRAG
from agentic_rag.agents.hybrid_retriever import HybridRetriever
from agentic_rag.compliance.filters import ComplianceFilter
from agentic_rag.multimodal.vlm_processor import MultimodalRAG

def test_agentic_rag():
    print("=" * 60)
    print("🧪 TESTING AGENTIC RAG PIPELINE")
    print("=" * 60)
    
    # Test 1: Base Agentic RAG
    print("\n📌 Test 1: Base Agentic RAG")
    agent = AgenticRAGBase()
    response = agent.run("What is the leave policy and how many days do I get?")
    print(f"Response: {response[:200]}...")
    
    # Test 2: Corrective RAG
    print("\n📌 Test 2: Corrective RAG (Web Search Fallback)")
    crag = CorrectiveRAG()
    result = crag.run("What is the latest AI trend?")  # Should use web search
    print(f"Source: {result['source']}")
    print(f"Context: {result['context'][:200]}...")
    
    # Test 3: Hybrid Retrieval
    print("\n📌 Test 3: Hybrid Retrieval (BM25 + Semantic)")
    hybrid = HybridRetriever()
    # Index your documents first
    from services.rag_engine import rag_engine
    docs = rag_engine.collection.get()['documents']
    hybrid.index_documents(docs)
    results = hybrid.search("policy number 12345")
    print(f"Found {len(results)} results")
    
    # Test 4: Compliance Filter
    print("\n📌 Test 4: Compliance Filter")
    compliance = ComplianceFilter()
    test_docs = ["Student ID: 123, Grade: A", "Sensitive: 456"]
    safe_docs = compliance.owasp_filter(test_docs)
    print(f"Filtered {len(safe_docs)} documents")
    
    print("\n✅ All tests completed!")

if __name__ == "__main__":
    test_agentic_rag()