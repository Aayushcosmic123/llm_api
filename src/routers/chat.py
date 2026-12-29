
from fastapi import APIRouter

from src.schemas.chat import (
    ChatRequest,
    ChatResponse
)

from src.schemas.error import ErrorResponse

from src.core.dependencies import ChatServiceDep


router = APIRouter(

    prefix="/chat",

    tags=["Chat"],

    responses={

        422: {"model": ErrorResponse},

        429: {"model": ErrorResponse},

        500: {"model": ErrorResponse},

        502: {"model": ErrorResponse},

        503: {"model": ErrorResponse},

        504: {"model": ErrorResponse}
    }
)


@router.post(
    "",
    response_model=ChatResponse
)
def chat(

    request: ChatRequest,

    service: ChatServiceDep

) -> ChatResponse:

    result = service.chat(request.prompt)

    return ChatResponse(

        answer=result.text,

        provider=result.provider,

        model=result.model,

        finish_reason=result.finish_reason,

        usage=result.usage,

        latency_seconds=result.latency_seconds
    )
