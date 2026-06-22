# api.py – FastAPI Production API

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import uvicorn
from adaptive_rag import run_rag, pretty_print_result

app = FastAPI(
    title="Agentic RAG API",
    description="Production-ready Agentic Adaptive RAG System",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    question: str
    user_id: Optional[str] = "anonymous"
    stream: Optional[bool] = False

class QueryResponse(BaseModel):
    question: str
    answer: str
    steps: List[str]
    sources: List[Dict]
    hallucination_check: bool

@app.post("/rag/ask", response_model=QueryResponse)
async def ask_question(request: QueryRequest):
    try:
        result = run_rag(request.question, user_id=request.user_id)
        return QueryResponse(
            question=result["question"],
            answer=result["answer"],
            steps=result["steps"],
            sources=result.get("relevant_docs", []),
            hallucination_check=result["hallucination_check"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/rag/health")
async def health_check():
    return {"status": "healthy", "service": "Agentic RAG"}

@app.get("/rag/docs")
async def get_docs():
    from adaptive_rag import collection
    return {"document_count": collection.count()}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)