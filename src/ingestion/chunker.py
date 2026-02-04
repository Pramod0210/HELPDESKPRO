# from src.core.config import CHUNK_SIZE, CHUNK_OVERLAP

# def chunk_text(text: str):
#     chunks = []
#     start = 0
#     length = len(text)

#     while start < length:
#         end = start + CHUNK_SIZE
#         chunks.append(text[start:end])
#         start = end - CHUNK_OVERLAP

#     return [c.strip() for c in chunks if c.strip()]

# src/ingestion/chunker.py

import re
from typing import List, Dict


CHUNK_SIZE = 400
CHUNK_OVERLAP = 50


def normalize_text(text: str) -> str:
    """
    Clean excessive whitespace and normalize formatting.
    """
    text = text.replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def split_by_headings(text: str) -> List[str]:

    heading_pattern = r"\n(?=(?:#{1,6}\s|[A-Z][^\n]{5,80}\n))"
    sections = re.split(heading_pattern, text)
    return [s.strip() for s in sections if s.strip()]


def sliding_window(text: str, size: int, overlap: int) -> List[str]:
    """
    Sliding window chunking for long sections.
    """
    words = text.split()
    chunks = []

    start = 0
    while start < len(words):
        end = start + size
        chunk_words = words[start:end]
        chunks.append(" ".join(chunk_words))
        start += size - overlap

    return chunks


def chunk_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> List[Dict]:
    """
    Main chunking function.
    Returns list of chunks with metadata.
    """
    text = normalize_text(text)
    sections = split_by_headings(text)

    chunks: List[Dict] = []
    chunk_id = 0

    for section_idx, section in enumerate(sections):
        words = section.split()

        # Small section → keep intact
        if len(words) <= chunk_size:
            chunks.append(
                {
                    "id": chunk_id,
                    "text": section,
                    "section_index": section_idx,
                }
            )
            chunk_id += 1
            continue

        # Large section → sliding window
        sub_chunks = sliding_window(
            text=section,
            size=chunk_size,
            overlap=overlap,
        )

        for sub in sub_chunks:
            chunks.append(
                {
                    "id": chunk_id,
                    "text": sub,
                    "section_index": section_idx,
                }
            )
            chunk_id += 1

    return chunks
