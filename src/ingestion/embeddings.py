from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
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

def ensure_collection(vector_size: int):
    if not qdrant.collection_exists(QDRANT_COLLECTION):
        qdrant.create_collection(
            collection_name=QDRANT_COLLECTION,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE,
            ),
        )

# def embed_texts(texts: list[str]) -> list[list[float]]:
#     response = client.embeddings.create(
#         model=EMBEDDING_MODEL,
#         input=texts,
#     )
#     return [d.embedding for d in response.data]

def embed_texts(chunks: list) -> list[list[float]]:
    valid_chunks = []

    for c in chunks:
        if isinstance(c, str):
            text = c.strip()
        elif isinstance(c, dict) and "text" in c:
            text = str(c["text"]).strip()
        else:
            continue

        if text:
            valid_chunks.append(text)

    if not valid_chunks:
        raise ValueError("No valid text chunks to embed")

    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=valid_chunks,
    )

    return [d.embedding for d in response.data]



def store_embeddings(chunks: list[str], metadata: dict):
    embeddings = embed_texts(chunks)
    ensure_collection(len(embeddings[0]))

    points = [
        PointStruct(
            id=i,
            vector=embeddings[i],
            payload={
                "text": chunks[i],
                **metadata,
            },
        )
        for i in range(len(chunks))
    ]

    qdrant.upsert(
        collection_name=QDRANT_COLLECTION,
        points=points,
    )
