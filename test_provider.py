
from src.providers.factory import create_provider

from src.services.chat import ChatService

from src.core.exceptions import LLMError


def main():

    provider = create_provider()

    try:

        service = ChatService(provider)

        while True:

            prompt = input("\nYou: ").strip()

            if prompt.lower() == "exit":
                break

            if not prompt:
                continue

            try:

                response = service.chat(prompt)

                print("\nAnswer:")
                print(response.text)

                print("\nMetadata:")

                print(
                    response.model_dump_json(
                        indent=4,
                        exclude={"text"}
                    )
                )

            except LLMError as exc:

                print(
                    type(exc).__name__,
                    str(exc)
                )

    finally:

        provider.close()


if __name__ == "__main__":

    main()
