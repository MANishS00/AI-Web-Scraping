import os

from dotenv import load_dotenv
from groq import Groq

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
    user_prompt = f"""Context:
{context}

Question:
{question}"""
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
