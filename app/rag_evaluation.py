import json
from pathlib import Path

from app.rag_service import search_runbook


BASE_DIR = Path(__file__).resolve().parent.parent
EVALUATION_PATH = BASE_DIR / "data" / "rag_evaluation.json"


def evaluate_retrieval():
    with open(EVALUATION_PATH, "r", encoding="utf-8") as file:
        evaluation_data = json.load(file)

    total_precision = 0
    total_recall = 0

    for item in evaluation_data:
        question = item["question"]
        expected_ids = set(item["expected_chunk_ids"])

        results = search_runbook(question, top_k=1)
        retrieved_ids = [result["chunk_id"] for result in results]

        relevant_count = len(expected_ids.intersection(retrieved_ids))

        precision = relevant_count / len(retrieved_ids) if retrieved_ids else 0
        recall = relevant_count / len(expected_ids) if expected_ids else 0

        total_precision += precision
        total_recall += recall

        print("\nQuestion:", question)
        print("Expected chunks:", sorted(expected_ids))
        print("Retrieved chunks:", retrieved_ids)
        print(f"Precision@2: {precision:.2f}")
        print(f"Recall@2: {recall:.2f}")

    count = len(evaluation_data)

    if count:
        print("\n--- Overall Retrieval Evaluation ---")
        print(f"Average Precision@2: {total_precision / count:.2f}")
        print(f"Average Recall@2: {total_recall / count:.2f}")


if __name__ == "__main__":
    evaluate_retrieval()