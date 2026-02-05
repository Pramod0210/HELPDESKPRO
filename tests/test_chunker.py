from src.ingestion.chunker import chunk_text

def test_chunk_text_basic():
    text = "This is sentence one.\n\nThis is sentence two.\n\nThis is sentence three."

    chunks = chunk_text(text)

    # Basic sanity checks
    assert isinstance(chunks, list)
    assert len(chunks) >= 1

    # Each chunk must expose text content
    for chunk in chunks:
        if isinstance(chunk, str):
            assert chunk.strip() != ""
        elif isinstance(chunk, dict):
            assert "text" in chunk
            assert isinstance(chunk["text"], str)
            assert chunk["text"].strip() != ""
        else:
            raise AssertionError(f"Unsupported chunk type: {type(chunk)}")
