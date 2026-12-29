
import os

from google import genai
from google.genai import types
from google.genai import errors
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ["GEMINI_API_KEY"]
MODEL = os.environ["GEMINI_MODEL"]


def create_chat(client: genai.Client):

    return client.chats.create(

        model=MODEL,

        config=types.GenerateContentConfig(

            system_instruction=(
                "You are an experienced Python tutor."
                " Provide practical examples."
            ),

            max_output_tokens=2048
        )
    )


def main():

    with genai.Client(api_key=API_KEY) as client:

        chat = create_chat(client)

        while True:

            message = input("\nYou: ").strip()

            if message.lower() == "exit":
                break

            if message.lower() == "clear":

                chat = create_chat(client)

                print("Conversation cleared.")

                continue

            if message.lower() == "history":

                for content in chat.get_history():

                    print(content.model_dump_json(indent=2))

                continue

            if not message:
                continue

            try:

                response = chat.send_message(message)

                print("\nGemini:", response.text)

                usage = response.usage_metadata

                if usage:

                    print("\n--- Token Usage ---")

                    print(
                        "Input:",
                        usage.prompt_token_count
                    )

                    print(
                        "Output:",
                        usage.candidates_token_count
                    )

                    print(
                        "Thinking:",
                        usage.thoughts_token_count or 0
                    )

                    print(
                        "Total:",
                        usage.total_token_count
                    )

            except errors.APIError as e:

                print("API Error:", e.code)

                print("Message:", e.message)


if __name__ == "__main__":

    main()
