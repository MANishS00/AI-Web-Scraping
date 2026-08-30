from fastapi import FastAPI
from httpcore import request
from pydantic import BaseModel

from app.services.scraper import fetch_webpage, extract_document
from app.services.chunker import chunk_text
from app.services.pinecone_store import upsert_chunks
from app.services.pinecone_store import search_chunks
from app.services.groq_service import generate_answer
from app.services.context import build_context
from app.services.crawler import crawl_and_store


app = FastAPI(
    title="Web RAG API",
    version="0.5.0"
)

class URLRequest(BaseModel):
    url: str

class QuestionRequest(BaseModel):
    question: str
    top_k: int = 5
    document_id: str | None = None

class CrawlRequest(BaseModel):
    url: str
    max_pages: int = 20
    max_depth: int = 2

@app.get("/")
async def root():
    return {
        "message": "Web RAG API is running"
    }


@app.post("/ingest")
async def ingest_url(request: URLRequest):

    html = await fetch_webpage(
        request.url
    )

    document = extract_document(
        html,
        request.url
    )

    chunks = chunk_text(
        document["content"],
        chunk_size=1000,
        overlap=200
    )

    upsert_chunks(
        chunks=chunks,
        url=document["url"],
        title=document["title"]
    )

    return {
        "url": document["url"],
        "title": document["title"],
        "chunk_count": len(chunks),
        "message": "Document successfully stored in Pinecone"
    }

@app.post("/search")
async def search(request: QuestionRequest):

    chunks = search_chunks(
        query=request.question,
        top_k=request.top_k,
        document_id=request.document_id
    )

    return {
        "question": request.question,
        "results": chunks
    }

@app.post("/ask")
async def ask_question(request: QuestionRequest):

    chunks = search_chunks(
        query=request.question,
        top_k=request.top_k
    )
    context = build_context(chunks)
    answer = generate_answer(
        question=request.question,
        context=context
    )

    sources = []
    for chunk in chunks:
        source = {
            "title": chunk["title"],
            "url": chunk["url"]
        }
        if source not in sources:
            sources.append(source)
    return {
        "question": request.question,
        "answer": answer,
        "sources": sources
    }

@app.post("/crawl")
async def crawl(request: CrawlRequest):

    result = await crawl_and_store(
        start_url=request.url,
        max_pages=request.max_pages,
        max_depth=request.max_depth
    )

    return result
