from unittest.mock import patch, MagicMock
from src.rag.generator import generate_answer

@patch("src.rag.generator.client")
def test_generate_answer(mock_client):
    mock_client.chat.completions.create.return_value.choices = [
        MagicMock(message=MagicMock(content="Mock answer"))
    ]

    answer = generate_answer(
        "What is procedural memory?",
        ["Procedural memory stores skills."]
    )

    assert answer == "Mock answer"
