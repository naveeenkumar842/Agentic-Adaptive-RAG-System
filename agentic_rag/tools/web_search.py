# agentic_rag/tools/web_search.py

"""
Web Search Tool for Corrective RAG
Uses Tavily API for real-time web search
"""

import os
from typing import List, Dict, Any
from langchain_community.tools import TavilySearchResults

class WebSearchTool:
    """
    Web search tool with Tavily API
    Use when documents are insufficient or outdated
    """
    
    def __init__(self):
        self.api_key = os.getenv("TAVILY_API_KEY")
        if not self.api_key:
            print("⚠️ TAVILY_API_KEY not set. Using mock search.")
            self.tool = None
        else:
            self.tool = TavilySearchResults(
                api_key=self.api_key,
                max_results=5,
                include_answer=True,
                include_raw_content=True
            )
    
    def search(self, query: str) -> List[Dict[str, Any]]:
        """
        Perform web search and return results
        """
        if not self.tool:
            # Mock search for development
            return self._mock_search(query)
        
        try:
            results = self.tool.invoke(query)
            return results
        except Exception as e:
            print(f"⚠️ Web search error: {e}")
            return self._mock_search(query)
    
    def _mock_search(self, query: str) -> List[Dict[str, Any]]:
        """Mock search for development without API key"""
        return [{
            'content': f'Mock search result for "{query}". Please set TAVILY_API_KEY for real results.',
            'title': 'Mock Result',
            'url': 'https://example.com'
        }]

# Global instance
web_search_tool = WebSearchTool()