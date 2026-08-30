import os

from dotenv import load_dotenv
from pinecone import Pinecone


load_dotenv()


PINECONE_API_KEY = os.getenv(
    "PINECONE_API_KEY"
)

INDEX_NAME = os.getenv(
    "PINECONE_INDEX_NAME",
    "web-rag-index"
)


pc = Pinecone(
    api_key=PINECONE_API_KEY
)


def create_index():

    if pc.has_index(INDEX_NAME):

        print(
            f"Index '{INDEX_NAME}' already exists."
        )

        return

    pc.create_index_for_model(
        name=INDEX_NAME,
        cloud="aws",
        region="us-east-1",
        embed={
            "model": "llama-text-embed-v2",
            "field_map": {
                "text": "text"
            }
        }
    )

    print(
        f"Index '{INDEX_NAME}' created."
    )


def get_index():

    return pc.Index(
        INDEX_NAME
    )


def upsert_chunks(
    chunks: list,
    url: str,
    title: str,
    document_id: str
):

    index = get_index()

    records = []

    for chunk in chunks:

        records.append({
            "_id": f"{url}#{chunk['chunk_id']}",
            "text": chunk["text"],
            "url": url,
            "title": title,
            "chunk_id": chunk["chunk_id"]
        })

    index.upsert_records(
        namespace=document_id,
        records=records
    )



def search_chunks(
    query: str,
    top_k: int = 5,
    document_id: str | None = None
):

    index = get_index()

    namespace = document_id or "default"

    results = index.search(
        namespace=namespace,
        query={
            "inputs": {
                "text": query
            },
            "top_k": top_k
        },
        fields=[
            "text",
            "url",
            "title",
            "chunk_id"
        ]
    )

    chunks = []

    for result in results.result.hits:

        chunks.append({
            "id": result.id,
            "score": result.score,
            "text": result.fields.get(
                "text",
                ""
            ),
            "url": result.fields.get(
                "url",
                ""
            ),
            "title": result.fields.get(
                "title",
                ""
            ),
            "chunk_id": result.fields.get(
                "chunk_id",
                0
            )
        })

    return chunks
