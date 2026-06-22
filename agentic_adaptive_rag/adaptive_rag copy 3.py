# adaptive_rag.py – PRODUCTION READY (Real Web Search + ChromaDB)

import os
import uuid
from typing import List, Dict, Any, TypedDict
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_community.tools import TavilySearchResults
from langchain_tavily import TavilySearch
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.prompts import ChatPromptTemplate
import chromadb
from sentence_transformers import SentenceTransformer

load_dotenv()

# ============================================
# SECTION 1: STATE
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
# SECTION 2: LLM (Groq)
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
# SECTION 3: REAL WEB SEARCH (Tavily)
# ============================================

web_search = TavilySearchResults(
    api_key=os.getenv("TAVILY_API_KEY"),
    max_results=3,
    include_answer=True,
    include_raw_content=True
)

# ============================================
# SECTION 4: VECTOR DATABASE (ChromaDB)
# ============================================

# Initialize embedding model
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

# Initialize ChromaDB
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(
    name="documents",
    metadata={"hnsw:space": "cosine"}
)

def add_documents_to_chroma(texts: List[str], metadatas: List[Dict] = None):
    """Add documents to ChromaDB"""
    if not texts:
        return
    
    if metadatas is None:
        metadatas = [{} for _ in texts]
    
    ids = [str(uuid.uuid4()) for _ in texts]
    embeddings = embedding_model.encode(texts).tolist()
    
    collection.add(
        documents=texts,
        metadatas=metadatas,
        ids=ids,
        embeddings=embeddings
    )
    print(f"✅ Added {len(texts)} documents to ChromaDB")

def retrieve_documents(query: str, top_k: int = 3) -> List[Dict]:
    """Retrieve documents from ChromaDB using semantic search"""
    # Generate embedding for query
    query_embedding = embedding_model.encode(query).tolist()
    
    # Search ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=['documents', 'metadatas', 'distances']
    )
    
    # Format results
    formatted_results = []
    if results['documents'] and len(results['documents']) > 0:
        for i in range(len(results['documents'][0])):
            formatted_results.append({
                'content': results['documents'][0][i],
                'source': results['metadatas'][0][i].get('source', 'unknown'),
                'score': 1 - results['distances'][0][i] if results['distances'] else 1.0
            })
    
    return formatted_results

# ============================================
# SECTION 5: SAMPLE DATA (Ingest documents)
# ============================================

def ingest_sample_documents():
    """Ingest sample documents into ChromaDB"""
    
    # Sample documents
    documents = [
        "Django is a high-level Python web framework that encourages rapid development and clean, pragmatic design.",
        "FastAPI is a modern, fast web framework for building APIs with Python 3.8+ based on standard Python type hints.",
        "Hyderabad is the capital of Telangana, India. It is known for its rich history, culture, and technology industry.",
        "PostgreSQL is a powerful, open-source object-relational database system with a strong reputation for reliability.",
        "Docker is a set of platform as a service products that use OS-level virtualization to deliver software in packages called containers.",
        "Kubernetes is an open-source container orchestration system for automating software deployment, scaling, and management.",
        "LangChain is a framework for developing applications powered by language models.",
        "RAG stands for Retrieval-Augmented Generation. It combines information retrieval with LLM generation."
    ]
    
    metadatas = [
        {"source": "django.txt", "topic": "web_framework"},
        {"source": "fastapi.txt", "topic": "web_framework"},
        {"source": "hyderabad.txt", "topic": "geography"},
        {"source": "postgres.txt", "topic": "database"},
        {"source": "docker.txt", "topic": "devops"},
        {"source": "kubernetes.txt", "topic": "devops"},
        {"source": "langchain.txt", "topic": "ai"},
        {"source": "rag.txt", "topic": "ai"}
    ]
    
    add_documents_to_chroma(documents, metadatas)
    print("✅ Sample documents ingested into ChromaDB")

# Ingest on first run
# Uncomment the line below to ingest documents (run once)
# ingest_sample_documents()

# ============================================
# SECTION 6: NODES
# ============================================

def route_query(state: AgentState) -> AgentState:
    """Decide: Document Search, Web Search, or Direct Answer"""
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a query router. Decide how to answer the question.
        
        Options:
        1. 'documents' - If the question is about company-specific information, technology, or internal data
        2. 'web' - If the question is about general knowledge, latest news, or real-time data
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

def retrieve_docs(state: AgentState) -> AgentState:
    """Retrieve documents from ChromaDB"""
    docs = retrieve_documents(state["question"])
    state["documents"] = docs
    state["steps"].append(f"Retrieved {len(docs)} documents from ChromaDB")
    return state

def web_search_node(state: AgentState) -> AgentState:
    """Search the web for information"""
    try:
        results = web_search.invoke(state["question"])
        state["web_results"] = results
        state["steps"].append(f"Web search returned {len(results)} results")
    except Exception as e:
        state["web_results"] = []
        state["steps"].append(f"Web search failed: {e}")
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
# SECTION 7: BUILD GRAPH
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
# SECTION 8: RUN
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
    # First, ingest sample documents (run once)
    print("📥 Ingesting sample documents...")
    ingest_sample_documents()
    print("✅ Documents ingested!\n")
    
    # Test questions
    questions = [
        "What is Django?",
        "What is Docker?",
        "What is the capital of Telangana?",
        "Hello, how are you?"
    ]
    
    for q in questions:
        run_rag(q)
        print("\n" + "-"*60 + "\n")