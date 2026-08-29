from typing import List, Dict


def chunk_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 100
) -> List[Dict]:

    if not text:
        return []

    if overlap >= chunk_size:
        raise ValueError(
            "overlap must be smaller than chunk_size"
        )
    chunks = []
    start = 0
    text_length = len(text)
    chunk_index = 0

    while start < text_length:
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append({
                "chunk_id": chunk_index,
                "text": chunk,
                "start": start,
                "end": min(end, text_length)
            })

            chunk_index += 1
        start += chunk_size - overlap
    return chunks
