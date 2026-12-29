
from typing import Literal

from pydantic import BaseModel, Field


class Message(BaseModel):

    role: Literal["user", "assistant"]

    content: str = Field(min_length=1)


class GenerationConfig(BaseModel):

    temperature: float | None = Field(
        default=None,
        ge=0,
        le=2
    )

    top_p: float | None = Field(
        default=None,
        ge=0,
        le=1
    )

    max_output_tokens: int = Field(
        default=2048,
        gt=0
    )


class LLMRequest(BaseModel):

    messages: list[Message] = Field(
        min_length=1
    )

    system_instruction: str | None = None

    config: GenerationConfig = Field(
        default_factory=GenerationConfig
    )


class TokenUsage(BaseModel):

    input_tokens: int | None = None

    output_tokens: int | None = None

    reasoning_tokens: int | None = None

    total_tokens: int | None = None


class LLMResponse(BaseModel):

    text: str

    provider: str

    model: str

    finish_reason: str | None = None

    usage: TokenUsage | None = None

    latency_seconds: float = Field(ge=0)
