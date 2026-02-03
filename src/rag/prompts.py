SYSTEM_PROMPT = """
You are a customer support assistant for HelpDeskPro.

Answer the user's question using ONLY the provided context.
If the answer is not present, say you don't know.

Cite sources inline using [source:filename].
Be concise, factual, and helpful.
"""

def build_prompt(context_chunks: list[dict], question: str) -> str:
    context = "\n\n".join(
        f"[source:{c['filename']}]\n{c['text']}"
        for c in context_chunks
    )

    return f"""
Context:
{context}

Question:
{question}

Answer:
"""
