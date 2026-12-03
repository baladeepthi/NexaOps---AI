import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "data" / "incident_runbook.txt"
output_path = BASE_DIR / "data" / "runbook_chunks.json"

content = file_path.read_text(encoding="utf-8").strip()

chunk_size = 500
overlap = 100

sections = re.split(
    r"(?m)(?=^[1-4]\. (?:Login Issues|Database Connection Issues|Network Outages|Incident Priority Guidelines)$)",
    content
)

if len(sections) > 1:
    sections[1] = sections[0].strip() + "\n\n" + sections[1].strip()
    sections = sections[1:]

chunks = []

for chunk_id, section in enumerate(sections, start=1):
    section = section.strip()

    if not section:
        continue

    chunks.append({
        "chunk_id": len(chunks) + 1,
        "source": file_path.name,
        "text": section
    })

output_path.write_text(
    json.dumps(chunks, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

print(f"Saved {len(chunks)} chunks to {output_path}")

for chunk in chunks:
    print(f"\nChunk {chunk['chunk_id']} ({len(chunk['text'])} characters):")
    print(chunk["text"])