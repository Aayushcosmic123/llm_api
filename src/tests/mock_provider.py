
from src.providers.base import LLMProvider

from src.schemas.llm import (
    LLMRequest,
    LLMResponse,
    TokenUsage
)


class MockProvider(LLMProvider):

    def __init__(self):

        self.closed = False

        self.call_count = 0

    def generate(
        self,
        request: LLMRequest
    ) -> LLMResponse:

        if self.closed:
            raise RuntimeError("Provider is closed")

        self.call_count += 1

        return LLMResponse(

            text="This is a mock LLM response.",

            provider="mock",

            model="mock-model",

            finish_reason="STOP",

            usage=TokenUsage(
                input_tokens=10,
                output_tokens=20,
                reasoning_tokens=0,
                total_tokens=30
            ),

            latency_seconds=0.01
        )

    def count_tokens(
        self,
        request: LLMRequest
    ) -> int:

        return 10

    def close(self) -> None:

        self.closed = True
