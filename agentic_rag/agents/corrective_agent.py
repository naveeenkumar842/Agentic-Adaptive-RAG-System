# agentic_rag/agents/corrective_agent.py

"""
Corrective RAG (CRAG): Evaluates document relevance and falls back to web search
"""

import os
from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from services.rag_engine import rag_engine

class CorrectiveRAG:
    """CRAG Pipeline with mock web search fallback"""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0,
            api_key=os.getenv("OPENAI_API_KEY")
        )
    
    def _mock_web_search(self, query: str) -> List[Dict]:
        """Mock web search when no API key is available"""
        return [{
            'content': f'Mock search result for "{query}". (Set TAVILY_API_KEY for real results)',
            'title': 'Mock Result',
            'url': 'https://example.com'
        }]
    
    def _evaluate_relevance(self, query: str, documents: List[str]) -> List[bool]:
        """Evaluate if each document is relevant"""
        if not documents:
            return []
        
        evaluations = []
        for doc in documents:
            prompt = f"""
Question: {query}

Document: {doc[:500]}

Is this document RELEVANT to answering the question? Answer ONLY "YES" or "NO".
"""
            try:
                response = self.llm.invoke(prompt)
                is_relevant = "YES" in response.content.upper()
            except:
                # If LLM fails, assume relevant
                is_relevant = True
            evaluations.append(is_relevant)
        
        return evaluations
    
    def run(self, query: str) -> Dict[str, Any]:
        """Run the CRAG pipeline"""
        # Step 1: Retrieve from your existing RAG
        try:
            doc_results = rag_engine.search(query, top_k=5)
            documents = [r['content'] for r in doc_results]
        except:
            documents = []
        
        # Step 2: Evaluate relevance
        if documents:
            relevance_scores = self._evaluate_relevance(query, documents)
            relevant_docs = [doc for doc, rel in zip(documents, relevance_scores) if rel]
        else:
            relevant_docs = []
            relevance_scores = []
        
        # Step 3: If ALL documents are irrelevant → web search
        if not relevant_docs:
            print("⚠️ No relevant documents found. Falling back to web search...")
            web_results = self._mock_web_search(query)
            context = "\n\n".join([r['content'] for r in web_results])
            
            return {
                'source': 'web_search',
                'context': context,
                'relevance_scores': relevance_scores
            }
        
        # Step 4: Use relevant documents
        context = "\n\n".join(relevant_docs)
        return {
            'source': 'documents',
            'context': context,
            'relevance_scores': relevance_scores
        }

# For testing
if __name__ == "__main__":
    crag = CorrectiveRAG()
    result = crag.run("What is the latest AI news?")
    print(f"Source: {result['source']}")
    print(f"Context: {result['context'][:200]}...")