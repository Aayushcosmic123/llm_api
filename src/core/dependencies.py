
from typing import Annotated
from collections.abc import Iterator

from fastapi import Depends

from src.core.config import (
    Settings,
    get_settings
)

from src.providers.base import LLMProvider

from src.providers.factory import create_provider

from src.services.chat import ChatService


SettingsDep = Annotated[
    Settings,
    Depends(get_settings)
]


def get_provider(
    config: SettingsDep
) -> Iterator[LLMProvider]:

    provider = create_provider(config)

    try:

        yield provider

    finally:

        provider.close()


ProviderDep = Annotated[
    LLMProvider,
    Depends(get_provider)
]


def get_chat_service(
    provider: ProviderDep,
    config: SettingsDep
) -> ChatService:

    return ChatService(

        provider=provider,

        temperature=config.temperature,

        max_output_tokens=config.max_output_tokens
    )


ChatServiceDep = Annotated[
    ChatService,
    Depends(get_chat_service)
]
