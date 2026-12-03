import json
from pathlib import Path

from app.rag_service import search_runbook


BASE_DIR = Path(__file__).resolve().parent.parent
EVALUATION_PATH = BASE_DIR / "data" / "rag_evaluation.json"


def test_rag_retrieval_evaluation():
    with open(EVALUATION_PATH, "r", encoding="utf-8") as f:
        evaluation_data = json.load(f)

    for item in evaluation_data:
        results = search_runbook(item["question"], top_k=1)

        expected_ids = set(item["expected_chunk_ids"])
        retrieved_ids = {
            result["chunk_id"] for result in results
        }

        assert expected_ids.intersection(retrieved_ids), (
            f"Expected chunks {expected_ids}, "
            f"but retrieved {retrieved_ids} "
            f"for question: {item['question']}"
        )