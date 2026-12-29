
from abc import ABC, abstractmethod

from src.schemas.llm import (
    LLMRequest,
    LLMResponse
)


class LLMProvider(ABC):

    @abstractmethod
    def generate(
        self,
        request: LLMRequest
    ) -> LLMResponse:

        pass

    @abstractmethod
    def count_tokens(
        self,
        request: LLMRequest
    ) -> int:

        pass

    @abstractmethod
    def close(self) -> None:

        pass
