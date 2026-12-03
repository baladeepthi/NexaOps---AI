import json
from pathlib import Path

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

chunks_path = Path("data/runbook_embeddings.json")
chunks = json.loads(chunks_path.read_text(encoding="utf-8"))

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

queries = [
    "How do I fix a database connection failure?",
    "How can I resolve a login issue?",
    "What should I do during a network outage?",
    "How do I choose an office chair?",
]

chunk_embeddings = [chunk["embedding"] for chunk in chunks]

query_embeddings = model.encode(queries)

for query, query_embedding in zip(queries, query_embeddings):
    scores = cosine_similarity(
        [query_embedding],
        chunk_embeddings,
    )[0]

    ranked_results = sorted(
        zip(scores, chunks),
        key=lambda item: item[0],
        reverse=True,
    )

    print(f"\nQuestion: {query}")
    print("\nMost relevant chunks:\n")

    for score, chunk in ranked_results[:2]:
        print(f"Chunk ID: {chunk['chunk_id']}")
        print(f"Source: {chunk['source']}")
        print(f"Similarity score: {score:.4f}")
        print(f"Text: {chunk['text'][:250]}")
        print("-" * 50)