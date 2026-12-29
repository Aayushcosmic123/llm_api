from src.providers.base import LLMProvider

from src.schemas.llm import (
    LLMRequest,
    LLMResponse
)


class MockProvider(LLMProvider):

    def generate(
        self,
        request: LLMRequest
    ) -> LLMResponse:

        return LLMResponse(

            text="This is a mock LLM response.",

            provider="mock",

            model="mock-model",

            latency_seconds=0
        )

    def count_tokens(
        self,
        request: LLMRequest
    ) -> int:

        return 10

    def close(self) -> None:

        pass


 