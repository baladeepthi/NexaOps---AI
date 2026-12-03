import json

from pathlib import Path

file_path = Path(__file__).resolve().parent.parent / "data" / "incident.json"

try:
    with open(file_path, "r") as file:
        incident = json.load(file)

    print("incident loaded successfully")
    print(incident)

except FileNotFoundError:
    print("Incident file not found.")
except  json.JSONDecodeError:
    print("Invalid JSON format.")