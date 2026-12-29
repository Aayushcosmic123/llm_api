
import logging

from fastapi import FastAPI, Request

from fastapi.responses import JSONResponse, Response

from fastapi.exceptions import RequestValidationError

from starlette.exceptions import (
    HTTPException as StarletteHTTPException
)

from src.schemas.error import (
    ErrorResponse,
    ErrorInfo,
    ErrorDetail
)

from src.core.exceptions import (
    LLMError,
    LLMAuthenticationError,
    LLMRateLimitError,
    LLMQuotaError,
    LLMTimeoutError,
    LLMUnavailableError,
    LLMInvalidRequestError,
    LLMGenerationError
)


logger = logging.getLogger(__name__)


LLM_ERROR_MAP = {

    LLMRateLimitError: (
        429,
        "LLM_RATE_LIMIT",
        "LLM rate limit exceeded"
    ),

    LLMQuotaError: (
        503,
        "LLM_QUOTA_EXCEEDED",
        "LLM provider quota unavailable"
    ),

    LLMTimeoutError: (
        504,
        "LLM_TIMEOUT",
        "LLM request timed out"
    ),

    LLMUnavailableError: (
        503,
        "LLM_UNAVAILABLE",
        "LLM provider unavailable"
    ),

    LLMAuthenticationError: (
        502,
        "LLM_AUTHENTICATION_FAILED",
        "LLM provider authentication failed"
    ),

    LLMInvalidRequestError: (
        502,
        "LLM_INVALID_REQUEST",
        "LLM provider rejected the request"
    ),

    LLMGenerationError: (
        502,
        "LLM_GENERATION_FAILED",
        "LLM could not generate a response"
    ),

    LLMError: (
        500,
        "LLM_ERROR",
        "Unexpected LLM error"
    )
}


def build_error_response(
    status_code: int,
    code: str,
    message: str,
    details: list[ErrorDetail] | None = None,
    headers: dict[str, str] | None = None
) -> JSONResponse:

    response = ErrorResponse(

        error=ErrorInfo(
            code=code,
            message=message,
            details=details
        )
    )

    return JSONResponse(

        status_code=status_code,

        content=response.model_dump(
            mode="json"
        ),

        headers=headers
    )


async def handle_llm_error(
    request: Request,
    exc: LLMError
):

    for exception_class in type(exc).__mro__:

        if exception_class in LLM_ERROR_MAP:

            status, code, message = (
                LLM_ERROR_MAP[exception_class]
            )

            break

    else:

        status = 500
        code = "LLM_ERROR"
        message = "Unexpected LLM error"

    logger.warning(
        "LLM failure: %s %s - %s",
        request.method,
        request.url.path,
        code
    )

    return build_error_response(
        status_code=status,
        code=code,
        message=message
    )


async def handle_validation_error(
    request: Request,
    exc: RequestValidationError
):

    details = [

        ErrorDetail(

            field=".".join(
                str(part)
                for part in error["loc"]
            ),

            message=error["msg"],

            type=error["type"]
        )

        for error in exc.errors()
    ]

    return build_error_response(

        status_code=422,

        code="VALIDATION_ERROR",

        message="Request validation failed",

        details=details
    )


async def handle_http_error(
    request: Request,
    exc: StarletteHTTPException
):

    if (
        exc.status_code < 200
        or exc.status_code in {204, 205, 304}
    ):

        return Response(
            status_code=exc.status_code,
            headers=exc.headers
        )

    message = (
        exc.detail
        if isinstance(exc.detail, str)
        else "HTTP request failed"
    )

    return build_error_response(

        status_code=exc.status_code,

        code=f"HTTP_{exc.status_code}",

        message=message,

        headers=exc.headers
    )


async def handle_unexpected_error(
    request: Request,
    exc: Exception
):

    logger.error(

        "Unhandled exception: %s %s",

        request.method,

        request.url.path,

        exc_info=exc
    )

    return build_error_response(

        status_code=500,

        code="INTERNAL_SERVER_ERROR",

        message="An unexpected error occurred"
    )


def register_exception_handlers(
    app: FastAPI
) -> None:

    app.add_exception_handler(
        LLMError,
        handle_llm_error
    )

    app.add_exception_handler(
        RequestValidationError,
        handle_validation_error
    )

    app.add_exception_handler(
        StarletteHTTPException,
        handle_http_error
    )

    app.add_exception_handler(
        Exception,
        handle_unexpected_error
    )
