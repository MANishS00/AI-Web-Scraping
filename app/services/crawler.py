from collections import deque
from urllib.parse import urljoin, urlparse, urldefrag

from bs4 import BeautifulSoup

from app.services.scraper import (
    fetch_webpage,
    extract_document
)

from app.services.chunker import chunk_text
from app.services.pinecone_store import upsert_chunks
from urllib.parse import urlparse

def normalize_url(url: str) -> str:

    url, _ = urldefrag(url)

    parsed = urlparse(url)

    path = parsed.path.rstrip("/")

    if not path:
        path = "/"

    return (
        f"{parsed.scheme}://"
        f"{parsed.netloc}"
        f"{path}"
    )


def get_document_id(url: str) -> str:
    """
    Generate a stable document ID from the website domain.
    """

    return urlparse(url).netloc.lower()

def is_same_domain(
    url: str,
    base_url: str
) -> bool:

    url_domain = (
        urlparse(url)
        .netloc
        .lower()
    )

    base_domain = (
        urlparse(base_url)
        .netloc
        .lower()
    )

    return url_domain == base_domain


def extract_links(
    html: str,
    current_url: str,
    base_url: str
) -> list[str]:

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    links = set()

    for tag in soup.find_all(
        "a",
        href=True
    ):

        href = tag["href"].strip()

        if href.startswith((
            "#",
            "mailto:",
            "tel:",
            "javascript:"
        )):
            continue

        try:
            absolute_url = urljoin(
                current_url,
                href
            )

            normalized_url = normalize_url(
                absolute_url
            )

            parsed = urlparse(
                normalized_url
            )

            if parsed.scheme not in (
                "http",
                "https"
            ):
                continue

            if not is_same_domain(
                normalized_url,
                base_url
            ):
                continue

            links.add(
                normalized_url
            )
        except Exception as e:
            print(
                f"Skipping invalid or malformed URL '{href}': {e}"
            )

    return list(links)


async def crawl_website(
    start_url: str,
    max_pages: int = 20,
    max_depth: int = 2
) -> tuple[list[dict], int]:

    try:
        start_url = normalize_url(start_url)
    except Exception as e:
        print(f"Failed to normalize starting URL '{start_url}': {e}")

    queue = deque()

    queue.append(
        (start_url, 0)
    )

    visited = set()

    pages = []
    failed_fetches = 0

    while (
        queue
        and len(visited) < max_pages
    ):

        current_url, depth = queue.popleft()

        if current_url in visited:
            continue

        if depth > max_depth:
            continue

        print(
            f"Crawling: {current_url} "
            f"(depth={depth})"
        )

        visited.add(current_url)

        try:

            html = await fetch_webpage(
                current_url
            )

        except Exception as e:

            print(
                f"Failed to fetch "
                f"{current_url}: {e}"
            )
            failed_fetches += 1
            continue

        pages.append({
            "url": current_url,
            "html": html,
            "depth": depth
        })

        if depth >= max_depth:
            continue

        try:
            links = extract_links(
                html=html,
                current_url=current_url,
                base_url=start_url
            )

            for link in links:

                if link not in visited:

                    queue.append(
                        (
                            link,
                            depth + 1
                        )
                    )
        except Exception as e:
            print(
                f"Failed to extract links from "
                f"{current_url}: {e}"
            )

    return pages, failed_fetches


async def crawl_and_store(
    start_url: str,
    max_pages: int = 20,
    max_depth: int = 2
) -> dict:

    pages, failed_fetches = await crawl_website(
        start_url=start_url,
        max_pages=max_pages,
        max_depth=max_depth
    )
    document_id = get_document_id(
        start_url
    )   

    stored_pages = []

    total_chunks = 0

    for page in pages:

        url = page["url"]
        html = page["html"]

        try:

            document = extract_document(
                html,
                url
            )

            content = document["content"]

            if not content.strip():

                print(
                    f"No content found: {url}"
                )

                continue

            chunks = chunk_text(
                content,
                chunk_size=1000,
                overlap=200
            )

            if not chunks:

                print(
                    f"No chunks found: {url}"
                )

                continue

            upsert_chunks(
                chunks=chunks,
                url=document["url"],
                title=document["title"],
                document_id=document_id
            )

            stored_pages.append({
                "url": document["url"],
                "title": document["title"],
                "chunk_count": len(chunks)
            })

            total_chunks += len(chunks)

            print(
                f"Stored "
                f"{len(chunks)} chunks: {url}"
            )

        except Exception as e:

            print(
                f"Failed to process "
                f"{url}: {e}"
            )

    pages_failed = failed_fetches + (len(pages) - len(stored_pages))

    return {
        "start_url": start_url,
        "pages_crawled": len(pages),
        "pages_stored": len(stored_pages),
        "pages_failed": pages_failed,
        "total_chunks": total_chunks,
        "pages": stored_pages
    }
