import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


# ==================================================
# CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent
CHUNKS_PATH = BASE_DIR / "data" / "runbook_embeddings.json"

load_dotenv(BASE_DIR / ".env")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=api_key)

print("Availabe Gemin Models")
for item in client.models.list():
    print(item.name)

GEMINI_MODEL = "gemini-3.5-flash"

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)


# ==================================================
# LOAD RUNBOOK EMBEDDINGS
# ==================================================

def load_runbook_embeddings() -> list[dict]:
    return json.loads(
        CHUNKS_PATH.read_text(encoding="utf-8")
    )


RUNBOOK_CHUNKS = load_runbook_embeddings()


# ==================================================
# RUNBOOK SEARCH
# ==================================================

def search_runbook(query: str, top_k: int = 2) -> list[dict]:

    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    chunks = RUNBOOK_CHUNKS

    query_embedding = model.encode([query])

    chunk_embeddings = [
        chunk["embedding"]
        for chunk in chunks
    ]

    scores = cosine_similarity(
        query_embedding,
        chunk_embeddings
    )[0]

    ranked_results = sorted(
        zip(scores, chunks),
        key=lambda item: item[0],
        reverse=True
    )

    return [
        {
            "chunk_id": chunk["chunk_id"],
            "source": chunk["source"],
            "similarity_score": round(float(score), 4),
            "text": chunk["text"],
        }
        for score, chunk in ranked_results[:top_k]
    ]


# ==================================================
# RAG ANSWER GENERATION
# ==================================================

def generate_answer(query: str, top_k: int = 2) -> dict:

    results = search_runbook(
        query,
        top_k=top_k
    )

    # Relevance threshold / Guardrail

    if not results or results[0]["similarity_score"] < 0.35:

        return {
            "query": query,
            "answer": (
                "The provided runbook does not contain enough "
                "relevant information to answer this question."
            ),
            "sources": [],
        }

    # Prepare retrieved context

    context = "\n\n".join(
        f"Source: {item['source']}\n"
        f"Chunk ID: {item['chunk_id']}\n"
        f"Content: {item['text']}"
        for item in results
    )

    # Gemini prompt

    prompt = f"""
You are NexaOps AI, an enterprise IT operations assistant.

Answer the user's question using only the provided runbook context.
If the context does not contain enough information, clearly say so.
Do not invent troubleshooting steps.
Keep the answer clear and practical.
Mention the source chunk IDs used.

RUNBOOK CONTEXT:
{context}

USER QUESTION:
{query}
"""

    # Gemini API with retry mechanism

    response = None

    for attempt in range(3):

        try:

            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
            )

            break

        except Exception as error:

            error_message = str(error)

            if "503" in error_message or "UNAVAILABLE" in error_message:

                if attempt == 2:
                    raise

                time.sleep(2 ** attempt)

            else:
                raise

    # Return generated answer and sources

    return {
        "query": query,
        "answer": response.text or "No answer was generated.",
        "sources": [
            {
                "source": item["source"],
                "chunk_id": item["chunk_id"],
                "similarity_score": item["similarity_score"],
            }
            for item in results
        ],
    }