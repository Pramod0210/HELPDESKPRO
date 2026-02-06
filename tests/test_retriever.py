from unittest.mock import MagicMock, patch
from src.rag.retriever import retrieve_chunks

@patch("src.rag.retriever.client")
@patch("src.rag.retriever.qdrant")
def test_retrieve_chunks(mock_qdrant, mock_client):
    # Test embedding response
    mock_client.embeddings.create.return_value.data = [
        MagicMock(embedding=[0.1] * 1536)
    ]

    # Test Qdrant response points with valid score
    mock_qdrant.query_points.return_value.points = [
        MagicMock(payload={"text": "Chunk 1"}, score=0.9),
        MagicMock(payload={"text": "Chunk 2"}, score=0.8),
    ]

    chunks = retrieve_chunks("test question")

    assert chunks == ["Chunk 1", "Chunk 2"]
