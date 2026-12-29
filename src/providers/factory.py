
from src.core.config import (
    Settings,
    get_settings
)

from src.providers.base import LLMProvider

from src.providers.gemini import GeminiProvider


def create_provider(
    config: Settings | None = None
) -> LLMProvider:

    if config is None:

        config = get_settings()

    match config.llm_provider:

        case "gemini":

            return GeminiProvider(

                api_key=(
                    config.gemini_api_key
                    .get_secret_value()
                ),

                model=config.gemini_model,

                timeout_seconds=(
                    config.llm_timeout_seconds
                )
            )

        case _:

            raise ValueError(
                "Unsupported LLM provider"
            )
