import os

from google import genai
from dotenv import load_dotenv

from src.utils.retry import retry

load_dotenv()

MODEL = os.environ["GEMINI_MODEL"]


@retry(max_attempts=3)
def generate(
    client: genai.Client,
    prompt: str
):

    return client.models.generate_content(
        model=MODEL,
        contents=prompt
    )


with genai.Client(
    api_key=os.environ["GEMINI_API_KEY"]
) as client:

    response = generate(
        client,
        "Explain Python decorators."
    )

    print(response.text)