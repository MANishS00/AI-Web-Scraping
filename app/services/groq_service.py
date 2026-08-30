import os

from dotenv import load_dotenv
from groq import Groq, APIStatusError

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

def generate_answer(
    question: str,
    context: str
) -> str:
    system_prompt = """You are a helpful question-answering assistant.
Answer the user's question using ONLY the provided context.
Rules:
1. Do not use outside knowledge.
2. Do not invent or hallucinate information.
3. If the context does not contain enough information,
   clearly say that the answer cannot be found in the
   provided content.
4. Give a clear and concise answer."""

    current_context = context

    for attempt in range(5):
        user_prompt = f"""Context:
{current_context}

Question:
{question}"""

        try:
            chat_completion = client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ],
                model="groq/compound-mini"
            )
            return chat_completion.choices[0].message.content
        except APIStatusError as e:
            if e.status_code == 413:
                print(f"Groq API returned HTTP 413 (Request Entity Too Large). Reducing context size (attempt {attempt + 1})...")
                parts = current_context.split("\n\nSOURCE ")
                if len(parts) <= 1:
                    if len(current_context) > 500:
                        current_context = current_context[:len(current_context) // 2]
                    else:
                        raise e
                else:
                    parts.pop()
                    current_context = "\n\nSOURCE ".join(parts)
            else:
                raise e

    raise Exception("Failed to generate answer due to persistent HTTP 413 (Request Entity Too Large) errors.")
