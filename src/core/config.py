
from functools import lru_cache
from typing import Literal

from pydantic import (
    Field,
    SecretStr,
    field_validator
)

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)


class Settings(BaseSettings):

    model_config = SettingsConfigDict(

        env_file=".env",

        env_file_encoding="utf-8",

        case_sensitive=False,

        extra="ignore",

        frozen=True,

        hide_input_in_errors=True
    )

    # Application configuration

    app_name: str = "GenAI Backend"

    app_version: str = "1.0.0"

    environment: Literal[
        "development",
        "testing",
        "production"
    ] = "development"

    debug: bool = False

    # Provider configuration

    llm_provider: Literal["gemini"] = "gemini"

    gemini_api_key: SecretStr = Field(
        min_length=1
    )

    gemini_model: str = Field(
        default="gemini-2.5-flash",
        min_length=1
    )

    # Generation configuration

    temperature: float = Field(
        default=0.7,
        ge=0,
        le=2
    )

    max_output_tokens: int = Field(
        default=2048,
        gt=0
    )

    # Network configuration

    llm_timeout_seconds: float = Field(
        default=120,
        gt=0
    )

    @field_validator("gemini_api_key")
    @classmethod
    def validate_api_key(
        cls,
        value: SecretStr
    ) -> SecretStr:

        if not value.get_secret_value().strip():

            raise ValueError(
                "Gemini API key cannot be empty"
            )

        return value


@lru_cache
def get_settings() -> Settings:

    return Settings()
