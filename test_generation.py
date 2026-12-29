
import os
import time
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
    "x-goog-api-key": API_KEY
}


def generate(
    prompt: str,
    thinking_budget: int
) -> None:

    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": prompt}
                ]
            }
        ],

        "generationConfig": {
            "maxOutputTokens": 4096,

            "thinkingConfig": {
                "thinkingBudget": thinking_budget,
                "includeThoughts": True
            }
        }
    }

    start = time.perf_counter()

    response = httpx.post(
        URL,
        headers=headers,
        json=payload,
        timeout=120.0
    )

    elapsed = time.perf_counter() - start

    if response.is_error:
        print(response.text)

    response.raise_for_status()

    data = response.json()

    candidates = data.get("candidates", [])

    if not candidates:
        print("No candidates returned")
        print(data.get("promptFeedback"))
        return

    candidate = candidates[0]

    parts = candidate.get(
        "content", {}
    ).get("parts", [])

    thoughts = []
    answers = []

    for part in parts:

        text = part.get("text", "")

        if part.get("thought", False):
            thoughts.append(text)

        elif text:
            answers.append(text)

    usage = data.get("usageMetadata", {})

    print("\nThinking budget:", thinking_budget)

    print("\nThought summary:")
    print("\n".join(thoughts) or "Not returned")

    print("\nFinal answer:")
    print("\n".join(answers) or "No answer")

    print("\n--- Metrics ---")

    print("Input tokens:",
          usage.get("promptTokenCount"))

    print("Answer tokens:",
          usage.get("candidatesTokenCount"))

    print("Thinking tokens:",
          usage.get("thoughtsTokenCount", 0))

    print("Total tokens:",
          usage.get("totalTokenCount"))

    print("Finish reason:",
          candidate.get("finishReason"))

    print("Latency:",
          round(elapsed, 2), "seconds")


if __name__ == "__main__":

    prompt = input("Enter prompt: ")

    budget = int(input("Thinking budget: "))

    generate(prompt, budget)
