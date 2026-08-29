import httpx
from bs4 import BeautifulSoup


async def fetch_webpage(url: str) -> str:
    async with httpx.AsyncClient(
        follow_redirects=True,
        timeout=20.0,
        headers={
            "User-Agent": (
                "Mozilla/5.0 "
                "(Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 "
                "(KHTML, like Gecko) "
                "Chrome/139.0 Safari/537.36"
            )
        },
    ) as client:

        response = await client.get(url)

        response.raise_for_status()

        return response.text


def extract_document(html: str, url: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")

    # Extract title
    title = ""

    if soup.title:
        title = soup.title.get_text(strip=True)

    # Extract meta description
    description = ""

    meta_description = soup.find(
        "meta",
        attrs={"name": "description"}
    )

    if meta_description:
        description = meta_description.get("content", "")

    # Remove unnecessary elements
    for element in soup([
        "script",
        "style",
        "nav",
        "footer",
        "header",
        "noscript",
        "svg"
    ]):
        element.decompose()

    # Try to find the main content
    main_content = soup.find("main")

    if main_content:
        content = main_content.get_text(
            separator=" ",
            strip=True
        )
    else:
        content = soup.get_text(
            separator=" ",
            strip=True
        )

    return {
        "url": url,
        "title": title,
        "description": description,
        "content": content,
    }
