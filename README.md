# AI Web RAG

A lightweight Retrieval-Augmented Generation (RAG) application that crawls a website, extracts content, stores it in a vector database, and answers questions using a Groq LLM.

This project is built with FastAPI, BeautifulSoup, Pinecone, and Groq to let you turn a website into a question-answering knowledge source.

## Features

- Crawl a website within the same domain
- Extract readable page content and metadata
- Split content into chunks for retrieval
- Store chunks in Pinecone for semantic search
- Answer questions from the indexed site content using Groq
- Expose the workflow through a small FastAPI API

## Tech Stack

- Python 3.10+
- FastAPI
- Uvicorn
- BeautifulSoup4
- Pinecone
- Groq
- HTTPX
- Python dotenv

## Project Structure

```text
AI Web RAG/
├── app/
│   ├── main.py
│   ├── init_pinecone.py
│   └── services/
│       ├── chunker.py
│       ├── context.py
│       ├── crawler.py
│       ├── groq_service.py
│       ├── pinecone_store.py
│       └── scraper.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## How It Works

1. The API receives a website URL.
2. The crawler fetches pages from that domain and follows internal links.
3. Page content is extracted and cleaned.
4. Text is split into chunks.
5. Chunks are stored in a Pinecone index.
6. A question is embedded and searched against the stored content.
7. The most relevant chunks are passed to Groq for final answer generation.

## Prerequisites

Before running the project, make sure you have:

- Python 3.10 or newer
- A Pinecone account and API key
- A Groq API key
- Internet access to crawl the target website

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/AI-Web-RAG.git
cd AI-Web-RAG
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root with:

```env
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=web-rag-index
GROQ_API_KEY=your_groq_api_key
```

### 5. Create the Pinecone index

```bash
python -m app.init_pinecone
```

## Run the API

```bash
uvicorn app.main:app --reload
```

The API will be available at:

- http://127.0.0.1:8000
- Swagger docs: http://127.0.0.1:8000/docs

## API Endpoints

### GET `/`

Health check endpoint.

Example response:

```json
{
  "message": "Web RAG API is running"
}
```

### POST `/sources`

Add a source website to crawl and index.

Request body:

```json
{
  "url": "https://example.com"
}
```

Example response:

```json
{
  "source_id": "example.com",
  "url": "https://example.com",
  "status": "ready",
  "pages_crawled": 12,
  "pages_stored": 10,
  "pages_failed": 2
}
```

### POST `/chat`

Ask a question based on the indexed source.

Request body:

```json
{
  "source_id": "example.com",
  "question": "What is this website about?",
  "top_k": 5
}
```

Example response:

```json
{
  "question": "What is this website about?",
  "answer": "This site provides information about...",
  "sources": [
    {
      "title": "Example Page",
      "url": "https://example.com/page"
    }
  ]
}
```

## Notes

- The crawler only follows links from the same domain.
- `max_pages` and `max_depth` are configurable in the crawl logic.
- For best results, use a website with clear, structured content.
- The RAG system answers using only the indexed content and does not rely on outside knowledge.

## License

This project is currently unlicensed. Add a license if you plan to publish it publicly on GitHub.

## Future Improvements

- Add authentication for the API
- Add background job processing for crawling
- Support multiple sources and namespaces
- Improve chunking and ranking quality
- Add a frontend UI for querying the system
- Add tests for crawler, embedding, and answer generation flows
