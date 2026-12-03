from app.rag_service import search_runbook, generate_answer
from unittest.mock import patch
import pytest


def test_search_runbook_returns_results():
    results = search_runbook(
        "How do I fix a database connection failure?",
        top_k=2,
    )

    assert len(results) == 2
    assert "chunk_id" in results[0]
    assert "source" in results[0]
    assert "similarity_score" in results[0]
    assert "text" in results[0]


def test_generate_answer_returns_answer_and_sources():
    mock_response = {
        "query": "How do I fix a database connection failure?",
        "answer": "Check database credentials and connectivity.",
        "sources": [
            {
                "source": "incident_runbook.txt",
                "chunk_id": 2,
                "similarity_score": 0.7161,
            }
        ],
    }

    with patch(
        "app.rag_service.search_runbook",
        return_value=[
            {
                "chunk_id": 2,
                "source": "incident_runbook.txt",
                "similarity_score": 0.7161,
                "text": "Check database credentials and connectivity.",
            }
        ],
    ), patch(
        "app.rag_service.client.models.generate_content",
        return_value=type(
            "MockResponse",
            (),
            {"text": mock_response["answer"]},
        )(),
    ):
        result = generate_answer(
            "How do I fix a database connection failure?",
            top_k=2,
        )

    assert result["query"] == mock_response["query"]
    assert result["answer"] == mock_response["answer"]
    assert len(result["sources"]) == 1

def test_generate_answer_handles_irrelevant_question():
    result = generate_answer(
        "How do I choose an office chair?",
        top_k=2,
    )

    assert "not contain enough relevant information" in result["answer"]
    assert result["sources"] == []

def test_search_runbook_rejects_empty_query():
    with pytest.raises(ValueError, match="Query cannot be empty"):
        search_runbook("   ")


def test_search_runbook_rejects_invalid_top_k():
    with pytest.raises(ValueError, match="top_k must be at least 1"):
        search_runbook("database connection", top_k=0)

def test_search_runbook_retrieves_relevant_database_content():
    results = search_runbook(
        "How do I fix a database connection failure?",
        top_k=2,
    )

    assert len(results) > 0
    assert results[0]["similarity_score"] >= 0.35
    assert any(
        "database" in result["text"].lower()
        or "connection" in result["text"].lower()
        for result in results
    )