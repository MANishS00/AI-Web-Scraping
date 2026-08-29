def build_context(chunks: list) -> str:

    context_parts = []

    for index, chunk in enumerate(chunks, start=1):

        context_parts.append(
            f"""
SOURCE {index}

Title: {chunk["title"]}
URL: {chunk["url"]}

Content:
{chunk["text"]}
"""
        )

    return "\n\n".join(context_parts)
