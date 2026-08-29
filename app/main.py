from fastapi import FastAPI
from pydantic import BaseModel

from app.services.scraper import fetch_webpage, extract_document
from app.services.chunker import chunk_text


app = FastAPI(
    title="Web RAG API",
    version="0.1.0"
)

class URLRequest(BaseModel):
    url: str

@app.get("/")
async def root():
    return {
        "message": "Web RAG API is running"
    }
@app.post("/ingest")
async def ingest_url(request: URLRequest):
    html = await fetch_webpage(request.url)
    document = extract_document(
        html,
        request.url
    )

    chunks = chunk_text(
        document["content"],
        chunk_size=500,
        overlap=100
    )

    for chunk in chunks:
        chunk["metadata"] = {
            "url": document["url"],
            "title": document["title"]
        }

    return {
        "url": document["url"],
        "title": document["title"],
        "description": document["description"],
        "chunk_count": len(chunks),
        "chunks": chunks
    }
