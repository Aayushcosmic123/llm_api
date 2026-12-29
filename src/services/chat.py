
from src.providers.base import LLMProvider

from src.schemas.llm import (
    Message,
    LLMRequest,
    LLMResponse,
    GenerationConfig
)


class ChatService:

    def __init__(
        self,
        provider: LLMProvider,
        temperature: float = 0.7,
        max_output_tokens: int = 2048
    ):

        self.provider = provider
        self.temperature = temperature
        self.max_output_tokens = max_output_tokens

    def chat(self, prompt: str) -> LLMResponse:

        request = LLMRequest(

            messages=[
                Message(
                    role="user",
                    content=prompt
                )
            ],

            system_instruction=(
                "You are an experienced programming tutor."
            ),

            config=GenerationConfig(
                temperature=self.temperature,
                max_output_tokens=self.max_output_tokens
            )
        )

        return self.provider.generate(request)
