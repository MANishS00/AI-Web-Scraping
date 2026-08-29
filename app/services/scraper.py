import httpx
from bs4 import BeautifulSoup


async def fetch_webpage(url: str) -> str:
    async with httpx.AsyncClient(
        follow_redirects=True,
        timeout=20.0
    ) as client:
        response = await client.get(url)
        response.raise_for_status()
        return response.text


def extract_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for element in soup(["script", "style", "nav", "footer", "header"]):
        element.decompose()
    text = soup.get_text(separator=" ", strip=True)
    return text
