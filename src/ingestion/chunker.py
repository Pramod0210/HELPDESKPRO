from src.core.config import CHUNK_SIZE, CHUNK_OVERLAP

def chunk_text(text: str):
    chunks = []
    start = 0
    length = len(text)

    while start < length:
        end = start + CHUNK_SIZE
        chunks.append(text[start:end])
        start = end - CHUNK_OVERLAP

    return [c.strip() for c in chunks if c.strip()]
