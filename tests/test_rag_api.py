from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import app

client = TestClient(app)


def test_rag_ask_endpoint():
    mock_result = {
        "query": "How do I fix a database connection failure?",
        "answer": "Check database credentials, connectivity, and service status.",
        "sources": [
            {
                "source": "incident_runbook.txt",
                "chunk_id": 2,
                "similarity_score": 0.71,
            }
        ],
    }

    with patch(
        "app.rag_router.generate_answer",
        return_value=mock_result,
    ):
        response = client.post(
            "/rag/ask",
            json={
                "query": "How do I fix a database connection failure?",
                "top_k": 2,
            },
        )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["message"] == "Answer generated successfully"

    result = data["data"]

    assert result["query"] == (
        "How do I fix a database connection failure?"
    )
    assert result["answer"] == (
        "Check database credentials, connectivity, and service status."
    )
    assert len(result["sources"]) == 1