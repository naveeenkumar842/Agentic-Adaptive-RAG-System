# agentic_rag/agents/corrective_agent.py

"""
Corrective RAG (CRAG): Evaluates document relevance and falls back to web search [citation:2][citation:7]
Based on paper: "Corrective Retrieval Augmented Generation" 
"""

import os
from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from langchain_community.tools import TavilySearchResults
from services.rag_engine import rag_engine

class CorrectiveRAG:
    """
    CRAG Pipeline:
    1. Retrieve documents
    2. Evaluate relevance (GPT-4 as judge) [citation:2]
    3. If relevant → use them
    4. If NOT relevant → web search fallback [citation:7]
    """
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0,
            api_key=os.getenv("OPENAI_API_KEY")
        )
        self.tavily = TavilySearchResults(
            api_key=os.getenv("TAVILY_API_KEY"),
            max_results=3
        )
    
    def _evaluate_relevance(self, query: str, documents: List[str]) -> List[bool]:
        """
        Evaluate if each document is relevant to the query.
        Uses GPT-4 as a relevance judge [citation:2]
        """
        if not documents:
            return []
        
        evaluations = []
        for doc in documents:
            prompt = f"""
Question: {query}

Document: {doc[:500]}

Is this document RELEVANT to answering the question? Answer ONLY "YES" or "NO".
"""
            response = self.llm.invoke(prompt)
            is_relevant = "YES" in response.content.upper()
            evaluations.append(is_relevant)
        
        return evaluations
    
    def run(self, query: str) -> Dict[str, Any]:
        """
        Run the CRAG pipeline [citation:2]
        """
        # Step 1: Retrieve from your existing RAG
        doc_results = rag_engine.search(query, top_k=5)
        documents = [r['content'] for r in doc_results]
        
        # Step 2: Evaluate relevance
        relevance_scores = self._evaluate_relevance(query, documents)
        
        # Step 3: Filter relevant documents
        relevant_docs = [
            doc for doc, rel in zip(documents, relevance_scores) if rel
        ]
        
        # Step 4: If ALL documents are irrelevant → web search [citation:7]
        if not relevant_docs:
            print("⚠️ No relevant documents found. Falling back to web search...")
            web_results = self.tavily.invoke(query)
            context = "\n\n".join([r['content'] for r in web_results])
            
            return {
                'source': 'web_search',
                'context': context,
                'relevance_scores': relevance_scores
            }
        
        # Step 5: Use relevant documents
        context = "\n\n".join(relevant_docs)
        return {
            'source': 'documents',
            'context': context,
            'relevance_scores': relevance_scores
        }

# Usage
crag = CorrectiveRAG()
result = crag.run("What is the latest ChatGPT memory feature?")  # Will fall back to web search