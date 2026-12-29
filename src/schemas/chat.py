
from pydantic import BaseModel, Field, field_validator

from src.schemas.llm import TokenUsage


class ChatRequest(BaseModel):

    prompt: str = Field(
        min_length=1,
        max_length=20000,
        description="Message sent to the LLM"
    )

    @field_validator("prompt")
    @classmethod
    def validate_prompt(cls, value: str) -> str:

        value = value.strip()

        if not value:

            raise ValueError(
                "Prompt cannot be empty"
            )

        return value


class ChatResponse(BaseModel):

    answer: str

    provider: str

    model: str

    finish_reason: str | None = None

    usage: TokenUsage | None = None

    latency_seconds: float = Field(ge=0)
