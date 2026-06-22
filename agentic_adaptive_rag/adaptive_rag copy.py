# adaptive_rag.py
# Agentic Adaptive RAG System with Self-Correction

import os
from typing import List, Dict, Any, TypedDict
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from langchain_community.tools import TavilySearchResults
from langgraph.graph import StateGraph, END
from langgraph.checkpoint import MemorySaver
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

# ============================================
# STEP 2.1: DEFINE STATE
# ============================================

class AgentState(TypedDict):
    question: str
    documents: List[Dict]
    relevant_docs: List[Dict]
    web_results: List[Dict]
    answer: str
    steps: List[str]
    needs_web_search: bool
    hallucination_check: bool

# ============================================
# STEP 2.2: INITIALIZE LLMs
# ============================================

# Main LLM for reasoning
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)

# Smaller LLM for grading (cost-efficient)
grader_llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)

# ============================================
# STEP 2.3: TOOLS
# ============================================

# Web Search Tool
web_search = TavilySearchResults(
    api_key=os.getenv("TAVILY_API_KEY"),
    max_results=3
)

# ============================================
# STEP 2.4: DOCUMENT RETRIEVER (Mock)
# ============================================

# In production, replace with your ChromaDB
def retrieve_documents(query: str) -> List[Dict]:
    """Retrieve documents from vector database"""
    # Mock documents for demo
    docs = [
        {"content": "Django is a high-level Python web framework.", "source": "sample.txt", "score": 0.85},
        {"content": "FastAPI is a modern Python web framework for APIs.", "source": "sample.txt", "score": 0.75},
        {"content": "Hyderabad is the capital of Telangana, India.", "source": "sample.txt", "score": 0.60},
    ]
    return docs

# ============================================
# STEP 2.5: NODES (The Agent Steps)
# ============================================

# NODE 1: Query Router
def route_query(state: AgentState) -> AgentState:
    """Decide: Document Search, Web Search, or Direct Answer"""
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a query router. Decide how to answer the question.
        
        Options:
        1. 'documents' - If the question is about company-specific information (HR, policies, internal data)
        2. 'web' - If the question is about general knowledge, latest news, or external facts
        3. 'direct' - If the question is a simple greeting or common knowledge
        
        Question: {question}
        
        Return ONLY one word: 'documents', 'web', or 'direct'"""),
        ("human", "{question}")
    ])
    
    chain = prompt | llm
    response = chain.invoke({"question": state["question"]})
    decision = response.content.strip().lower()
    
    state["steps"].append(f"Route: {decision}")
    return state

# NODE 2: Document Retrieval
def retrieve_docs(state: AgentState) -> AgentState:
    """Retrieve documents from vector DB"""
    
    docs = retrieve_documents(state["question"])
    state["documents"] = docs
    state["steps"].append(f"Retrieved {len(docs)} documents")
    return state

# NODE 3: Web Search
def web_search_node(state: AgentState) -> AgentState:
    """Search the web for information"""
    
    results = web_search.invoke(state["question"])
    state["web_results"] = results
    state["steps"].append(f"Web search returned {len(results)} results")
    return state

# NODE 4: Relevance Grader
def grade_relevance(state: AgentState) -> AgentState:
    """Evaluate if retrieved documents are relevant"""
    
    if not state["documents"]:
        state["relevant_docs"] = []
        state["needs_web_search"] = True
        return state
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a relevance grader. Check if the document is relevant to the question.
        
        Question: {question}
        Document: {document}
        
        Return ONLY 'YES' or 'NO'."""),
        ("human", "Is this document relevant?")
    ])
    
    relevant = []
    for doc in state["documents"]:
        chain = prompt | grader_llm
        response = chain.invoke({"question": state["question"], "document": doc["content"][:500]})
        if "YES" in response.content.upper():
            relevant.append(doc)
    
    state["relevant_docs"] = relevant
    state["needs_web_search"] = len(relevant) == 0
    state["steps"].append(f"Graded {len(relevant)} relevant documents")
    return state

# NODE 5: Generate Answer
def generate_answer(state: AgentState) -> AgentState:
    """Generate final answer using context"""
    
    # Build context from relevant docs or web results
    context = ""
    if state["relevant_docs"]:
        context = "\n\n".join([d["content"] for d in state["relevant_docs"]])
        source = "documents"
    elif state["web_results"]:
        context = "\n\n".join([r["content"] for r in state["web_results"]])
        source = "web"
    else:
        context = "No relevant information found."
        source = "none"
    
    prompt = f"""You are a helpful AI assistant. Answer the question based on the context provided.

    Context: {context}
    
    Question: {state["question"]}
    
    Answer:"""
    
    response = llm.invoke(prompt)
    state["answer"] = response.content
    state["steps"].append(f"Generated answer from {source}")
    return state

# NODE 6: Hallucination Check
def check_hallucination(state: AgentState) -> AgentState:
    """Verify if answer is grounded in context"""
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a hallucination checker. Check if the answer is grounded in the context.
        
        Context: {context}
        Answer: {answer}
        
        Return ONLY 'YES' (grounded) or 'NO' (hallucination)."""),
        ("human", "Is the answer grounded in the context?")
    ])
    
    context = ""
    if state["relevant_docs"]:
        context = "\n\n".join([d["content"] for d in state["relevant_docs"]])
    elif state["web_results"]:
        context = "\n\n".join([r["content"] for r in state["web_results"]])
    
    if not context:
        state["hallucination_check"] = True  # Skip if no context
        return state
    
    chain = prompt | grader_llm
    response = chain.invoke({"context": context, "answer": state["answer"]})
    state["hallucination_check"] = "YES" in response.content.upper()
    state["steps"].append(f"Hallucination check: {state['hallucination_check']}")
    return state

# ============================================
# STEP 2.6: BUILD THE GRAPH
# ============================================

# Create the graph
graph = StateGraph(AgentState)

# Add nodes
graph.add_node("route", route_query)
graph.add_node("retrieve_docs", retrieve_docs)
graph.add_node("web_search", web_search_node)
graph.add_node("grade_relevance", grade_relevance)
graph.add_node("generate_answer", generate_answer)
graph.add_node("check_hallucination", check_hallucination)

# Define edges
graph.set_entry_point("route")

# Conditional edges from route
def decide_route(state: AgentState):
    """Decide next step based on routing"""
    # The route decision is stored in steps
    # We need to determine based on the last step
    for step in reversed(state["steps"]):
        if "documents" in step:
            return "retrieve_docs"
        elif "web" in step:
            return "web_search"
        elif "direct" in step:
            return "generate_answer"
    return "retrieve_docs"  # Default

graph.add_conditional_edges(
    "route",
    decide_route,
    {
        "retrieve_docs": "retrieve_docs",
        "web_search": "web_search",
        "generate_answer": "generate_answer"
    }
)

# Document flow
graph.add_edge("retrieve_docs", "grade_relevance")
graph.add_edge("grade_relevance", "generate_answer")
graph.add_edge("web_search", "generate_answer")
graph.add_edge("generate_answer", "check_hallucination")
graph.add_edge("check_hallucination", END)

# Compile
memory = MemorySaver()
app = graph.compile(checkpointer=memory)

# ============================================
# STEP 2.7: RUN THE SYSTEM
# ============================================

def run_rag(question: str):
    """Execute the agentic RAG system"""
    
    initial_state = {
        "question": question,
        "documents": [],
        "relevant_docs": [],
        "web_results": [],
        "answer": "",
        "steps": [],
        "needs_web_search": False,
        "hallucination_check": False
    }
    
    result = app.invoke(initial_state)
    
    print("\n" + "="*60)
    print(f"🤖 QUESTION: {question}")
    print("="*60)
    
    print("\n🔍 REASONING STEPS:")
    for i, step in enumerate(result["steps"], 1):
        print(f"  {i}. {step}")
    
    print("\n📝 FINAL ANSWER:")
    print(result["answer"])
    
    if result["hallucination_check"]:
        print("\n✅ Hallucination Check: PASSED")
    else:
        print("\n⚠️ Hallucination Check: FAILED - Answer may not be grounded")
    
    return result

# ============================================
# STEP 2.8: TEST
# ============================================

if __name__ == "__main__":
    # Test questions
    questions = [
        "What is Django?",
        "What is the weather in Hyderabad?",
        "Hello, how are you?"
    ]
    
    for q in questions:
        run_rag(q)
        print("\n" + "-"*60 + "\n")