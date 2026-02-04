# from qdrant_client import QdrantClient
# from openai import OpenAI
# from src.core.config import (
#     OPENAI_API_KEY,
#     EMBEDDING_MODEL,
#     QDRANT_HOST,
#     QDRANT_PORT,
#     QDRANT_COLLECTION,
# )

# client = OpenAI(api_key=OPENAI_API_KEY)
# qdrant = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

# def retrieve_chunks(question: str, top_k: int = 4) -> list[str]:
#     embedding = client.embeddings.create(
#         model=EMBEDDING_MODEL,
#         input=question,
#     ).data[0].embedding

#     results = qdrant.query_points(
#         collection_name=QDRANT_COLLECTION,
#         query=embedding,
#         limit=top_k,
#     )

#     return [point.payload["text"] for point in results.points]

from qdrant_client import QdrantClient
from openai import OpenAI
from src.core.config import (
    OPENAI_API_KEY,
    EMBEDDING_MODEL,
    QDRANT_HOST,
    QDRANT_PORT,
    QDRANT_COLLECTION,
)

client = OpenAI(api_key=OPENAI_API_KEY)
qdrant = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)


def retrieve_chunks(question: str, top_k: int = 12) -> list[str]:
    # 1. Embed query
    embedding = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=question,
    ).data[0].embedding

    # 2. Over-retrieve for recall
    results = qdrant.query_points(
        collection_name=QDRANT_COLLECTION,
        query=embedding,
        limit=top_k,
        with_payload=True,
    ).points

    if not results:
        return []

    # 3. Filter gently by score (NOT strict)
    filtered = [
        p for p in results
        if p.score is None or p.score > 0.45
    ]

    # 4. Fallback: never return empty context
    if not filtered:
        filtered = results[:5]

    # 5. Safe payload extraction
    chunks = []
    for p in filtered:
        payload = p.payload or {}
        text = payload.get("text")
        if text:
            chunks.append(text)

    return chunks
