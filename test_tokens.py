
import os
import httpx

from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ["GEMINI_API_KEY"]
MODEL = os.environ["GEMINI_MODEL"]

BASE_URL = (
    "https://generativelanguage.googleapis.com/v1beta"
)

headers = {
    "x-goog-api-key": API_KEY
}


def count_tokens(contents: list[dict]) -> int:

    url = f"{BASE_URL}/models/{MODEL}:countTokens"

    payload = {
        "contents": contents
    }

    response = httpx.post(
        url,
        headers=headers,
        json=payload,
        timeout=30.0
    )

    response.raise_for_status()

    data = response.json()

    return data["totalTokens"]


contents = [
    {
        "role": "user",
        "parts": [
            {"text": "Explain Python generators."}
        ]
    }
]

total = count_tokens(contents)

print("Total tokens:", total)
