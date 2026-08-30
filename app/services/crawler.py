from collections import deque
from urllib.parse import urljoin, urlparse, urldefrag

from bs4 import BeautifulSoup

from app.services.scraper import (
    fetch_webpage,
    extract_document
)

from app.services.chunker import chunk_text
from app.services.pinecone_store import upsert_chunks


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

        # Ignore non-page links
        if href.startswith((
            "#",
            "mailto:",
            "tel:",
            "javascript:"
        )):
            continue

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

        # Only HTTP/HTTPS
        if parsed.scheme not in (
            "http",
            "https"
        ):
            continue

        # Same domain only
        if not is_same_domain(
            normalized_url,
            base_url
        ):
            continue

        links.add(
            normalized_url
        )

    return list(links)


async def crawl_website(
    start_url: str,
    max_pages: int = 20
) -> list[dict]:

    start_url = normalize_url(
        start_url
    )

    queue = deque([start_url])

    visited = set()

    pages = []

    while (
        queue
        and len(visited) < max_pages
    ):

        current_url = queue.popleft()

        if current_url in visited:
            continue

        print(
            f"Crawling: {current_url}"
        )

        visited.add(
            current_url
        )

        try:

            html = await fetch_webpage(
                current_url
            )

        except Exception as e:

            print(
                f"Failed to fetch "
                f"{current_url}: {e}"
            )

            continue

        pages.append({
            "url": current_url,
            "html": html
        })

        links = extract_links(
            html=html,
            current_url=current_url,
            base_url=start_url
        )

        for link in links:

            if link not in visited:
                queue.append(link)

    return pages


async def crawl_and_store(
    start_url: str,
    max_pages: int = 20
) -> dict:

    pages = await crawl_website(
        start_url=start_url,
        max_pages=max_pages
    )

    stored_pages = []

    total_chunks = 0

    for page in pages:

        url = page["url"]
        html = page["html"]

        try:

            # Use YOUR existing scraper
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

            # Use YOUR existing chunker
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

            # Store in Pinecone
            upsert_chunks(
                chunks=chunks,
                url=document["url"],
                title=document["title"]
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

    return {
        "start_url": start_url,
        "pages_crawled": len(pages),
        "pages_stored": len(stored_pages),
        "total_chunks": total_chunks,
        "pages": stored_pages
    }
