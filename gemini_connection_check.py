import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


def test_gemini_connection():
    env_path = Path(__file__).resolve().parent / ".env"
    load_dotenv(dotenv_path=env_path)

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key not found in .env")

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents="Reply with exactly: NexaOps AI connected",
    )

    assert response.text is not None
    assert "NexaOps AI connected" in response.text


if __name__ == "__main__":
    test_gemini_connection()