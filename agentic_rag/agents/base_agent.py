# agentic_rag/agents/base_agent.py

"""
Agentic RAG: LLM as a decision-maker that chooses tools dynamically
"""

import os
from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_react_agent
from langchain.prompts import PromptTemplate

class AgenticRAGBase:
    """Base Agentic RAG class - LLM decides which tools to use"""
    
    def __init__(self, llm_model="gpt-3.5-turbo"):
        self.llm = ChatOpenAI(
            model=llm_model,
            temperature=0.3,
            api_key=os.getenv("OPENAI_API_KEY")
        )
        self.tools = []
        self._register_base_tools()
    
    def _register_base_tools(self):
        """Register tools the agent can use"""
        from langchain.tools import Tool
        
        # Helper function to avoid import issues
        def retrieve_documents(query: str) -> str:
            try:
                from services.rag_engine import rag_engine
                results = rag_engine.search(query, top_k=3)
                return "\n\n".join([r['content'] for r in results])
            except Exception as e:
                return f"Error retrieving documents: {e}"
        
        def calculate(expression: str) -> str:
            try:
                # Safe eval with limited scope
                safe_dict = {"__builtins__": {}}
                result = eval(expression, safe_dict)
                return str(result)
            except Exception as e:
                return f"Calculation error: {e}"
        
        self.tools = [
            Tool(
                name="DocumentRetriever",
                func=retrieve_documents,
                description="Searches company documents for information. Use for policy, HR, or internal data."
            ),
            Tool(
                name="Calculator",
                func=calculate,
                description="Performs arithmetic calculations. Input should be a math expression like '2 + 2'."
            )
        ]
    
    def create_agent(self):
        """Create the LangChain agent"""
        # The correct prompt format for ReAct agent
        from langchain.prompts import PromptTemplate
        
        prompt = PromptTemplate.from_template(
            """You are an intelligent assistant with access to tools.

Available tools:
{tools}

Tool names: {tool_names}

Question: {input}

Thought: Let me think step by step. I need to use the right tool to answer this.
{agent_scratchpad}

Final Answer:"""
        )
        
        agent = create_react_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        self.executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=3
        )
        
        return self.executor
    
    def run(self, query: str) -> str:
        """Execute the agentic pipeline"""
        if not hasattr(self, 'executor'):
            self.create_agent()
        
        try:
            result = self.executor.invoke({"input": query})
            return result['output']
        except Exception as e:
            return f"Error: {e}"

# For testing
if __name__ == "__main__":
    agent = AgenticRAGBase()
    print(agent.run("What is the leave policy?"))