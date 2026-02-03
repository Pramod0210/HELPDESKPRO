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

def retrieve_chunks(question: str, top_k: int = 4) -> list[str]:
    embedding = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=question,
    ).data[0].embedding

    results = qdrant.query_points(
        collection_name=QDRANT_COLLECTION,
        query=embedding,
        limit=top_k,
    )

    return [point.payload["text"] for point in results.points]
