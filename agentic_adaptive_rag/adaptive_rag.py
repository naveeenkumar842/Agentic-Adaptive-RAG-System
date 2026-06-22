# adaptive_rag.py – COMPLETE PRODUCTION-READY AGENTIC RAG SYSTEM

import os
import uuid
import time
import json
from typing import List, Dict, Any, TypedDict, Optional
from pathlib import Path
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_community.tools import TavilySearchResults
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.prompts import ChatPromptTemplate
import chromadb
from sentence_transformers import SentenceTransformer
import numpy as np
import PyPDF2
from docx import Document
import pandas as pd
from PIL import Image
import pytesseract

load_dotenv()

# ============================================
# SECTION 1: STATE DEFINITION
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
    user_id: str
    conversation_history: List[Dict]

# ============================================
# SECTION 2: LLM INITIALIZATION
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
# SECTION 3: REAL WEB SEARCH
# ============================================

web_search = TavilySearchResults(
    api_key=os.getenv("TAVILY_API_KEY"),
    max_results=3,
    include_answer=True,
    include_raw_content=True
)

# ============================================
# SECTION 4: VECTOR DATABASE
# ============================================

embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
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
    collection.add(documents=texts, metadatas=metadatas, ids=ids, embeddings=embeddings)

def retrieve_documents(query: str, top_k: int = 3) -> List[Dict]:
    """Retrieve documents from ChromaDB"""
    query_embedding = embedding_model.encode(query).tolist()
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=['documents', 'metadatas', 'distances']
    )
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
# SECTION 5: HYBRID RETRIEVER (BM25 + Semantic)
# ============================================

class HybridRetriever:
    def __init__(self):
        self.documents = []
        self.bm25_index = None
    
    def index_documents(self, texts: List[str]):
        self.documents = texts
        from rank_bm25 import BM25Okapi
        tokenized = [doc.split() for doc in texts]
        self.bm25_index = BM25Okapi(tokenized)
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        if not self.bm25_index or not self.documents:
            return retrieve_documents(query, top_k)
        
        tokenized_query = query.split()
        bm25_scores = self.bm25_index.get_scores(tokenized_query)
        bm25_indices = np.argsort(bm25_scores)[::-1][:top_k]
        bm25_results = [{'content': self.documents[i], 'score': float(bm25_scores[i]), 'method': 'bm25'} for i in bm25_indices if bm25_scores[i] > 0]
        semantic_results = retrieve_documents(query, top_k)
        
        combined = self.reciprocal_rank_fusion(bm25_results, semantic_results)
        return combined[:top_k]
    
    def reciprocal_rank_fusion(self, results1, results2, k=60):
        scores = {}
        for rank, doc in enumerate(results1):
            score = 1 / (k + rank + 1)
            key = doc['content'][:100]
            if key not in scores:
                scores[key] = {'score': 0, 'content': doc['content']}
            scores[key]['score'] += score
        for rank, doc in enumerate(results2):
            score = 1 / (k + rank + 1)
            key = doc['content'][:100]
            if key not in scores:
                scores[key] = {'score': 0, 'content': doc['content']}
            scores[key]['score'] += score
        return sorted(scores.values(), key=lambda x: x['score'], reverse=True)

hybrid_retriever = HybridRetriever()

# ============================================
# SECTION 6: DOCUMENT INGESTION
# ============================================

def extract_pdf(file_path):
    text = ""
    try:
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() or ""
    except:
        pass
    return text

def extract_docx(file_path):
    text = ""
    try:
        doc = Document(file_path)
        text = '\n'.join([p.text for p in doc.paragraphs])
    except:
        pass
    return text

def extract_image(file_path):
    try:
        image = Image.open(file_path)
        return pytesseract.image_to_string(image)
    except:
        return ""

def ingest_documents(folder_path: str = "documents"):
    """Ingest all documents from a folder"""
    docs_dir = Path(folder_path)
    if not docs_dir.exists():
        docs_dir.mkdir()
        print(f"📁 Created {folder_path} folder. Add your documents there.")
        return 0
    
    documents = []
    metadatas = []
    all_texts = []
    
    for file_path in docs_dir.iterdir():
        if not file_path.is_file():
            continue
        content = ""
        suffix = file_path.suffix.lower()
        if suffix == '.txt':
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        elif suffix == '.pdf':
            content = extract_pdf(file_path)
        elif suffix == '.docx':
            content = extract_docx(file_path)
        elif suffix in ['.jpg', '.jpeg', '.png', '.gif']:
            content = extract_image(file_path)
        elif suffix in ['.xlsx', '.xls']:
            try:
                df = pd.read_excel(file_path)
                content = df.to_string()
            except:
                pass
        else:
            continue
        
        if content and len(content) > 50:
            documents.append(content)
            metadatas.append({'source': file_path.name})
            all_texts.append(content)
            print(f"✅ Ingested: {file_path.name}")
    
    if documents:
        add_documents_to_chroma(documents, metadatas)
        hybrid_retriever.index_documents(all_texts)
        print(f"✅ Total: {len(documents)} documents ingested")
    else:
        print("⚠️ No documents found. Add .txt, .pdf, .docx files to the 'documents' folder.")
    
    return len(documents)

# ============================================
# SECTION 7: AGENT NODES
# ============================================

def route_query(state: AgentState) -> AgentState:
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a query router. Decide how to answer the question.
        Options:
        1. 'documents' - For technology, company-specific, or internal data
        2. 'web' - For general knowledge, latest news, real-time data
        3. 'direct' - For simple greetings or common knowledge
        Question: {question}
        Return ONLY one word: 'documents', 'web', or 'direct'"""),
        ("human", "{question}")
    ])
    chain = prompt | llm
    response = chain.invoke({"question": state["question"]})
    decision = response.content.strip().lower()
    state["steps"].append(f"Route: {decision}")
    return state

def retrieve_docs_node(state: AgentState) -> AgentState:
    docs = hybrid_retriever.search(state["question"], top_k=5)
    state["documents"] = docs
    state["steps"].append(f"Retrieved {len(docs)} documents (hybrid search)")
    return state

def web_search_node(state: AgentState) -> AgentState:
    try:
        results = web_search.invoke(state["question"])
        state["web_results"] = results
        state["steps"].append(f"Web search returned {len(results)} results")
    except Exception as e:
        state["web_results"] = []
        state["steps"].append(f"Web search failed: {e}")
    return state

def grade_relevance(state: AgentState) -> AgentState:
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
    context = ""
    source = "none"
    if state["relevant_docs"]:
        context = "\n\n".join([d["content"] for d in state["relevant_docs"]])
        source = "documents"
    elif state["web_results"]:
        context = "\n\n".join([r["content"] for r in state["web_results"]])
        source = "web"
    else:
        context = "No relevant information found."
    
    prompt = f"""You are a helpful AI assistant. Answer the question based on the context provided.

Context: {context}

Question: {state["question"]}

Answer:"""
    
    response = llm.invoke(prompt)
    state["answer"] = response.content
    state["steps"].append(f"Generated answer from {source}")
    return state

def check_hallucination(state: AgentState) -> AgentState:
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
# SECTION 8: BUILD GRAPH
# ============================================

graph = StateGraph(AgentState)

graph.add_node("route", route_query)
graph.add_node("retrieve_docs", retrieve_docs_node)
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
# SECTION 9: RUN FUNCTION
# ============================================

conversation_history = {}

def run_rag(question: str, user_id: str = "user_1", stream: bool = False) -> Dict:
    """Execute the Agentic RAG system"""
    
    # Get conversation history
    if user_id not in conversation_history:
        conversation_history[user_id] = []
    
    history = conversation_history[user_id][-5:]  # Last 5 messages
    
    initial_state = {
        "question": question,
        "documents": [],
        "relevant_docs": [],
        "web_results": [],
        "answer": "",
        "steps": [],
        "needs_web_search": False,
        "hallucination_check": False,
        "user_id": user_id,
        "conversation_history": history
    }
    
    config = {"configurable": {"thread_id": user_id}}
    result = app.invoke(initial_state, config=config)
    
    # Update conversation history
    conversation_history[user_id].append({"role": "user", "content": question})
    conversation_history[user_id].append({"role": "assistant", "content": result["answer"]})
    
    # Streaming
    if stream:
        print("🔍 Answer: ", end="")
        for word in result["answer"].split():
            print(word, end=" ", flush=True)
            time.sleep(0.03)
        print("\n")
    
    return result

def pretty_print_result(result: Dict):
    """Print the result in a readable format"""
    print("\n" + "="*60)
    print(f"🤖 QUESTION: {result['question']}")
    print("="*60)
    print("\n🔍 REASONING STEPS:")
    for i, step in enumerate(result["steps"], 1):
        print(f"  {i}. {step}")
    print("\n📝 FINAL ANSWER:")
    print(result["answer"])
    if result.get("relevant_docs"):
        print("\n📚 SOURCES:")
        for doc in result["relevant_docs"]:
            print(f"  - {doc.get('source', 'Unknown')}")
    status = "✅ PASSED" if result["hallucination_check"] else "⚠️ FAILED"
    print(f"\n🔬 Hallucination Check: {status}")

# ============================================
# SECTION 10: MAIN
# ============================================

if __name__ == "__main__":
    print("="*60)
    print("🚀 AGENTIC ADAPTIVE RAG SYSTEM")
    print("="*60)
    
    # Create documents folder
    docs_dir = Path("documents")
    if not docs_dir.exists():
        docs_dir.mkdir()
        with open(docs_dir / "sample.txt", "w") as f:
            f.write("Django is a high-level Python web framework for rapid development.\n")
            f.write("FastAPI is a modern web framework for building APIs with Python.\n")
            f.write("Hyderabad is the capital of Telangana, India.\n")
            f.write("PostgreSQL is a powerful open-source relational database.\n")
            f.write("Docker containers package software for consistent deployment.\n")
        print("✅ Created sample documents in 'documents' folder")
    
    # Ingest documents
    print("\n📥 Ingesting documents...")
    count = ingest_documents("documents")
    
    print("\n" + "="*60)
    print("🤖 AGENTIC RAG READY! Type your questions or 'exit' to quit.")
    print("="*60)
    print("Examples: What is Django? | What is Docker? | What is the capital of India?")
    print("="*60)
    
    while True:
        try:
            question = input("\n❓ You: ").strip()
            if question.lower() in ['exit', 'quit', 'bye']:
                print("👋 Goodbye! Happy to help anytime.")
                break
            if not question:
                continue
            
            result = run_rag(question)
            pretty_print_result(result)
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")