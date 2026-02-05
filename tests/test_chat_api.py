from unittest.mock import patch

def test_chat_endpoint(client):
    with patch("src.api.routes.chat.retrieve_chunks") as mock_retrieve, \
         patch("src.api.routes.chat.generate_answer") as mock_generate:

        mock_retrieve.return_value = ["Context chunk"]
        mock_generate.return_value = "Final answer"

        response = client.post(
            "/chat/query",
            json={"question": "test question"}
        )

        assert response.status_code == 200
        assert "Final answer" in response.json()["answer"]
