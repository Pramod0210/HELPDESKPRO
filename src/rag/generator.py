from openai import OpenAI
from src.core.config import OPENAI_API_KEY, LLM_MODEL

client = OpenAI(api_key=OPENAI_API_KEY)

def generate_answer(question: str, chunks: list[str]) -> str:
    context = "\n\n".join(chunks)

    prompt = f"""
You are a customer support AI assistant.
Answer the question using ONLY the context below.
If the answer is not contained in the context, say you don't know.

Context:
{context}

Question:
{question}
"""

    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": "You are a helpful support assistant."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
    )

    return response.choices[0].message.content
