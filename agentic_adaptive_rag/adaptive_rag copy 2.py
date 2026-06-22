# adaptive_rag.py – GROQ VERSION (Working)

import os
from typing import List, Dict, Any, TypedDict
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

# ============================================
# STATE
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
# LLM (Groq – Free & Fast)
# ============================================

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)

grader_llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)

# ============================================
# TOOLS (Mock Web Search)
# ============================================

def mock_web_search(query: str) -> List[Dict]:
    """Mock web search for testing"""
    return [
        {"content": f"Search result for '{query}' - Mock data.", "url": "https://example.com"},
        {"content": f"Another result for '{query}' - This is a test.", "url": "https://example.com"}
    ]

# ============================================
# DOCUMENT RETRIEVER
# ============================================

def retrieve_documents(query: str) -> List[Dict]:
    """Retrieve documents from vector database"""
    docs = [
        {"content": "Django is a high-level Python web framework.", "source": "sample.txt", "score": 0.85},
        {"content": "FastAPI is a modern Python web framework for APIs.", "source": "sample.txt", "score": 0.75},
        {"content": "Hyderabad is the capital of Telangana, India.", "source": "sample.txt", "score": 0.60},
    ]
    return docs

# ============================================
# NODES
# ============================================

def route_query(state: AgentState) -> AgentState:
    """Decide: Document Search, Web Search, or Direct Answer"""
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a query router. Decide how to answer the question.
        
        Options:
        1. 'documents' - If the question is about company-specific information
        2. 'web' - If the question is about general knowledge, latest news
        3. 'direct' - If the question is a simple greeting
        
        Question: {question}
        
        Return ONLY one word: 'documents', 'web', or 'direct'"""),
        ("human", "{question}")
    ])
    
    chain = prompt | llm
    response = chain.invoke({"question": state["question"]})
    decision = response.content.strip().lower()
    
    state["steps"].append(f"Route: {decision}")
    return state

def retrieve_docs(state: AgentState) -> AgentState:
    """Retrieve documents from vector DB"""
    docs = retrieve_documents(state["question"])
    state["documents"] = docs
    state["steps"].append(f"Retrieved {len(docs)} documents")
    return state

def web_search_node(state: AgentState) -> AgentState:
    """Search the web for information"""
    results = mock_web_search(state["question"])
    state["web_results"] = results
    state["steps"].append(f"Web search returned {len(results)} results")
    return state

def grade_relevance(state: AgentState) -> AgentState:
    """Evaluate if retrieved documents are relevant"""
    if not state["documents"]:
        state["relevant_docs"] = []
        state["needs_web_search"] = True
        return state
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a relevance grader. Check if the document is relevant.
        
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

def generate_answer(state: AgentState) -> AgentState:
    """Generate final answer using context"""
    
    context = ""
    if state["relevant_docs"]:
        context = "\n\n".join([d["content"] for d in state["relevant_docs"]])
    elif state["web_results"]:
        context = "\n\n".join([r["content"] for r in state["web_results"]])
    else:
        context = "No relevant information found."
    
    prompt = f"""You are a helpful AI assistant. Answer the question based on the context provided.

Context: {context}

Question: {state["question"]}

Answer:"""
    
    response = llm.invoke(prompt)
    state["answer"] = response.content
    state["steps"].append("Generated answer")
    return state

def check_hallucination(state: AgentState) -> AgentState:
    """Verify if answer is grounded in context"""
    
    context = ""
    if state["relevant_docs"]:
        context = "\n\n".join([d["content"] for d in state["relevant_docs"]])
    elif state["web_results"]:
        context = "\n\n".join([r["content"] for r in state["web_results"]])
    
    if not context:
        state["hallucination_check"] = True
        return state
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a hallucination checker. Check if the answer is grounded in the context.
        
        Context: {context}
        Answer: {answer}
        
        Return ONLY 'YES' (grounded) or 'NO' (hallucination)."""),
        ("human", "Is the answer grounded in the context?")
    ])
    
    chain = prompt | grader_llm
    response = chain.invoke({"context": context, "answer": state["answer"]})
    state["hallucination_check"] = "YES" in response.content.upper()
    state["steps"].append(f"Hallucination check: {state['hallucination_check']}")
    return state

# ============================================
# BUILD GRAPH
# ============================================

graph = StateGraph(AgentState)

graph.add_node("route", route_query)
graph.add_node("retrieve_docs", retrieve_docs)
graph.add_node("web_search", web_search_node)
graph.add_node("grade_relevance", grade_relevance)
graph.add_node("generate_answer", generate_answer)
graph.add_node("check_hallucination", check_hallucination)

graph.set_entry_point("route")

def decide_route(state: AgentState):
    for step in reversed(state["steps"]):
        if "documents" in step:
            return "retrieve_docs"
        elif "web" in step:
            return "web_search"
        elif "direct" in step:
            return "generate_answer"
    return "retrieve_docs"

graph.add_conditional_edges(
    "route",
    decide_route,
    {
        "retrieve_docs": "retrieve_docs",
        "web_search": "web_search",
        "generate_answer": "generate_answer"
    }
)

graph.add_edge("retrieve_docs", "grade_relevance")
graph.add_edge("grade_relevance", "generate_answer")
graph.add_edge("web_search", "generate_answer")
graph.add_edge("generate_answer", "check_hallucination")
graph.add_edge("check_hallucination", END)

memory = MemorySaver()
app = graph.compile(checkpointer=memory)

# ============================================
# RUN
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
    
    config = {"configurable": {"thread_id": "1"}}
    result = app.invoke(initial_state, config=config)
    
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
        print("\n⚠️ Hallucination Check: FAILED")
    
    return result

if __name__ == "__main__":
    questions = [
        "What is Django?",
        "What is the weather in Hyderabad?",
        "Hello, how are you?"
    ]
    
    for q in questions:
        run_rag(q)
        print("\n" + "-"*60 + "\n")