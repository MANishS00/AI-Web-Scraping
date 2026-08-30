from urllib.parse import urlparse

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.services.pinecone_store import search_chunks
from app.services.groq_service import generate_answer
from app.services.context import build_context
from app.services.crawler import crawl_and_store


app = FastAPI(
    title="Web RAG API",
    version="1.0.0"
)


class SourceRequest(BaseModel):
    url: str


class ChatRequest(BaseModel):
    source_id: str
    question: str
    top_k: int = Field(
        default=5,
        ge=1,
        le=20
    )


@app.get("/")
async def root():

    return {
        "message": "Web RAG API is running"
    }



@app.post("/sources")
async def add_source(
    request: SourceRequest
):

    # Validate URL
    parsed = urlparse(
        request.url
    )

    if not parsed.scheme or not parsed.netloc:

        raise HTTPException(
            status_code=400,
            detail="Invalid URL"
        )

    document_id = parsed.netloc.lower()

    try:

        result = await crawl_and_store(
            start_url=request.url,
            max_pages=20,
            max_depth=2
        )

        return {
            "source_id": document_id,
            "url": request.url,
            "status": "ready",
            "pages_crawled": result[
                "pages_crawled"
            ],
            "pages_stored": result[
                "pages_stored"
            ],
            "pages_failed": result[
                "pages_failed"
            ]
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@app.post("/chat")
async def chat(
    request: ChatRequest
):

    chunks = search_chunks(
        query=request.question,
        top_k=request.top_k,
        document_id=request.source_id
    )

    if not chunks:

        return {
            "question": request.question,
            "answer": (
                "I couldn't find an answer "
                "in the provided website."
            ),
            "sources": []
        }

    context = build_context(
        chunks
    )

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
