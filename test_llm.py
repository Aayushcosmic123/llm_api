
import os
import json
import httpx

from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ["GEMINI_API_KEY"]
MODEL = os.environ["GEMINI_MODEL"]

BASE_URL = (
    "https://generativelanguage.googleapis.com/v1beta"
)

URL = f"{BASE_URL}/models/{MODEL}:generateContent"

headers = {
    "x-goog-api-key": API_KEY,
    "Content-Type": "application/json"
}

payload = {

    "systemInstruction": {
        "parts": [
            {
                "text": (
                    "You are an experienced Python tutor. "
                    "Explain concepts using practical examples."
                )
            }
        ]
    },

    "contents": [
        {
            "role": "user",
            "parts": [
                {
                    "text": "What is dependency injection?"
                }
            ]
        },{

            "role": "user",
            "parts": [
                {
                    "text": "What is python?"
                }
            ]
        }
    ]
}

response = httpx.post(
    URL,
    headers=headers,
    json=payload,
    timeout=120.0
)

response.raise_for_status()

data = response.json()

print(json.dumps(data, indent=4))
