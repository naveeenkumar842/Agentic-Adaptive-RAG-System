# agentic_rag/agents/base_agent.py

"""
Agentic RAG: LLM as a decision-maker that chooses tools dynamically
Based on LangGraph for multi-step execution [citation:1]
"""

import os
from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langchain.tools import Tool
from langchain.agents import AgentExecutor, create_react_agent
from langchain.prompts import PromptTemplate

class AgenticRAGBase:
    """
    Base Agentic RAG class - LLM decides which tools to use
    """
    
    def __init__(self, llm_model="gpt-3.5-turbo"):
        self.llm = ChatOpenAI(
            model=llm_model,
            temperature=0.3,
            api_key=os.getenv("OPENAI_API_KEY")
        )
        self.tools = []
        self._register_base_tools()
    
    def _register_base_tools(self):
        """Register tools the agent can use [citation:1]"""
        # 1. Document retriever (your existing RAG)
        from services.rag_engine import rag_engine
        
        def retrieve_documents(query: str) -> str:
            results = rag_engine.search(query, top_k=3)
            return "\n\n".join([r['content'] for r in results])
        
        # 2. Calculator tool
        def calculate(expression: str) -> str:
            try:
                return str(eval(expression))
            except:
                return "Invalid expression"
        
        self.tools = [
            Tool(
                name="DocumentRetriever",
                func=retrieve_documents,
                description="Searches company documents for information. Use for policy, HR, or internal data."
            ),
            Tool(
                name="Calculator",
                func=calculate,
                description="Performs arithmetic calculations. Input should be a math expression."
            )
        ]
    
    def create_agent(self):
        """Create the LangChain agent [citation:1]"""
        prompt = PromptTemplate.from_template("""
You are an intelligent assistant with access to tools.

Available tools:
{tools}

Tool names: {tool_names}

Question: {input}

Think step by step:
1. What information do I need?
2. Which tool should I use?
3. What was the result?

Answer:
""")
        
        agent = create_react_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        self.executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True
        )
        
        return self.executor
    
    def run(self, query: str) -> str:
        """Execute the agentic pipeline"""
        if not hasattr(self, 'executor'):
            self.create_agent()
        
        result = self.executor.invoke({"input": query})
        return result['output']

# Usage example
agent = AgenticRAGBase()
response = agent.run("What is the total leave policy and how many days are available?")