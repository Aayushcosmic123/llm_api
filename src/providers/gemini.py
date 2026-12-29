import time
import httpx

from google import genai
from google.genai import types, errors

from src.providers.base import LLMProvider
from src.schemas.llm import LLMRequest, LLMResponse, TokenUsage
from src.core.exceptions import (
    LLMError, LLMAuthenticationError, LLMRateLimitError,
    LLMQuotaError, LLMTimeoutError, LLMUnavailableError,
    LLMInvalidRequestError, LLMGenerationError,
)
from src.utils.retry import retry


class GeminiProvider(LLMProvider):
    def __init__(
    self,
    api_key: str,
    model: str,
    timeout_seconds: float = 120
):

     self.model = model

     self.client = genai.Client(

        api_key=api_key,

        http_options=types.HttpOptions(

            timeout=int(timeout_seconds * 1000)
        )
     )

    def _build_contents(self, request: LLMRequest) -> list[types.Content]:
        contents = []
        for message in request.messages:
            role = "model" if message.role == "assistant" else "user"
            contents.append(types.Content(
                role=role,
                parts=[types.Part(text=message.content)],
            ))
        return contents

    def _build_config(self, request: LLMRequest) -> types.GenerateContentConfig:
        return types.GenerateContentConfig(
            system_instruction=request.system_instruction,
            temperature=request.config.temperature,
            top_p=request.config.top_p,
            max_output_tokens=request.config.max_output_tokens,
        )

    @retry(max_attempts=3)
    def _execute_generation(self, request: LLMRequest) -> types.GenerateContentResponse:
        return self.client.models.generate_content(
            model=self.model,
            contents=self._build_contents(request),
            config=self._build_config(request),
        )

    def _map_api_error(self, exc: errors.APIError) -> LLMError:
        code = exc.code
        if code in {401, 403}:
            return LLMAuthenticationError("Provider authentication or permission failed")
        if code == 402:
            return LLMQuotaError("Provider billing or payment restriction")
        if code == 429:
            return LLMRateLimitError("Provider rate limit or quota exceeded")
        if code in {400, 404, 422}:
            return LLMInvalidRequestError("Invalid LLM request or model")
        if code in {408, 504}:
            return LLMTimeoutError("Provider request timed out")
        if code in {500, 502, 503}:
            return LLMUnavailableError("LLM provider temporarily unavailable")
        return LLMError("Unexpected provider error")

    def _extract_usage(self, response: types.GenerateContentResponse) -> TokenUsage | None:
        usage = response.usage_metadata
        if usage is None:
            return None
        return TokenUsage(
            input_tokens=usage.prompt_token_count,
            output_tokens=usage.candidates_token_count,
            reasoning_tokens=usage.thoughts_token_count,
            total_tokens=usage.total_token_count,
        )

    def generate(self, request: LLMRequest) -> LLMResponse:
        start = time.perf_counter()
        try:
            response = self._execute_generation(request)
        except errors.APIError as exc:

            print("Gemini status code:", exc.code)
            print("Gemini error message:", exc.message)

            raise self._map_api_error(exc) from exc
        except httpx.TimeoutException as exc:
            raise LLMTimeoutError("LLM request timed out") from exc
        except httpx.RequestError as exc:
            raise LLMUnavailableError("Could not communicate with provider") from exc

        elapsed = time.perf_counter() - start
        if not response.candidates:
            raise LLMGenerationError("No generation candidates returned")
        candidate = response.candidates[0]
        finish_reason = candidate.finish_reason.value if candidate.finish_reason else None
        if finish_reason not in {"STOP", "MAX_TOKENS"}:
            raise LLMGenerationError(f"Generation stopped: {finish_reason}")
        answer = response.text
        if not answer:
            raise LLMGenerationError("No text response returned")
        return LLMResponse(
            text=answer,
            provider="gemini",
            model=self.model,
            finish_reason=finish_reason,
            usage=self._extract_usage(response),
            latency_seconds=elapsed,
        )

    def count_tokens(self, request: LLMRequest) -> int:
        try:
            response = self.client.models.count_tokens(
                model=self.model,
                contents=self._build_contents(request),
            )
            if response.total_tokens is None:
                raise LLMGenerationError("Token count unavailable")
            return response.total_tokens
        except errors.APIError as exc:
            raise self._map_api_error(exc) from exc
        except httpx.TimeoutException as exc:
            raise LLMTimeoutError("Token counting timed out") from exc
        except httpx.RequestError as exc:
            raise LLMUnavailableError("Token counting request failed") from exc

    def close(self) -> None:
        self.client.close()
