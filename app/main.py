from fastapi import FastAPI
from pydantic import BaseModel

from app.services.scraper import fetch_webpage, extract_text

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
    text = extract_text(html)
    return {
        "url": request.url,
        "characters": len(text),
        "text": text
    }
