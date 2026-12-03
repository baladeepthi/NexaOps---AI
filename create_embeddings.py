import json
from pathlib import Path
from sentence_transformers import SentenceTransformer

chunks_path = Path("data/runbook_chunks.json")
output_path = Path("data/runbook_embeddings.json")

chunks = json.loads(chunks_path.read_text(encoding="utf-8"))

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

for chunk in chunks:
    embedding = model.encode(chunk["text"])
    chunk["embedding"] = embedding.tolist()

output_path.write_text(
    json.dumps(chunks, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

print(f"Embeddings created for {len(chunks)} chunks.")
print(f"Saved to: {output_path}")
print(f"Embedding dimensions: {len(chunks[0]['embedding'])}")