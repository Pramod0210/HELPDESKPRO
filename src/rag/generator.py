from openai import OpenAI
from src.core.config import OPENAI_API_KEY, LLM_MODEL

client = OpenAI(api_key=OPENAI_API_KEY)


def _extract_text_from_chunk(chunk) -> str:
    """Try to extract a text string from a chunk which may be a str, dict,
    or arbitrary object. Returns empty string when no usable text is found.
    """
    if isinstance(chunk, str):
        return chunk

    # common vector-store/document keys
    if isinstance(chunk, dict):
        for key in ("text", "content", "page_content", "chunk", "source"):
            v = chunk.get(key)
            if isinstance(v, str):
                return v
        # fallback: first string value
        for v in chunk.values():
            if isinstance(v, str):
                return v

    # Last resort: try attribute access
    for attr in ("text", "content", "page_content"):
        if hasattr(chunk, attr):
            v = getattr(chunk, attr)
            if isinstance(v, str):
                return v

    return ""


def generate_answer(question: str, chunks: list) -> str:
    # Defensive check: normalize chunks to strings and filter short/empty ones
    extracted = [_extract_text_from_chunk(c) for c in (chunks or [])]
    clean_chunks = [c.strip() for c in extracted if isinstance(c, str) and c.strip() and len(c.strip()) >= 20]

    if not clean_chunks:
        return "I don't know."

    context = "\n\n".join(clean_chunks)

    prompt = f"""
You are a knowledgeable AI assistant.

Use ONLY the information in the context below to answer the question.

Important rules:
- The answer may not appear as a single sentence in the context.
- You are allowed to summarize, combine, and infer information across multiple parts of the context.
- Do NOT add outside knowledge.
- If the context is clearly unrelated to the question, say: "I don't know."

Context:
{context}

Question:
{question}

Answer:
"""

    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You answer questions using provided documents. "
                    "You may summarize and synthesize but must stay grounded in the context."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
    )

    answer = response.choices[0].message.content.strip()

    # Final safety net
    if not answer:
        return "I don't know."

    return answer
