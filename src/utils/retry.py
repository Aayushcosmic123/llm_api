
import time
import random
import httpx

from functools import wraps
from typing import Callable, TypeVar, ParamSpec

from google.genai import errors


P = ParamSpec("P")
T = TypeVar("T")


RETRYABLE_STATUS_CODES = {
    408,
    429,
    500,
    502,
    503,
    504,
}


def is_retryable(exc: Exception) -> bool:

    if isinstance(exc, errors.APIError):

        return exc.code in RETRYABLE_STATUS_CODES

    if isinstance(
        exc,
        (httpx.ConnectError, httpx.ConnectTimeout)
    ):

        return True

    return False


def retry(
    max_attempts: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 30.0
):

    if max_attempts < 1:
        raise ValueError("At least one attempt required")

    if base_delay <= 0 or max_delay <= 0:
        raise ValueError("Delays must be positive")

    def decorator(
        func: Callable[P, T]
    ) -> Callable[P, T]:

        @wraps(func)
        def wrapper(
            *args: P.args,
            **kwargs: P.kwargs
        ) -> T:

            for attempt in range(max_attempts):

                try:

                    return func(*args, **kwargs)

                except Exception as exc:

                    if not is_retryable(exc):
                        raise

                    if attempt == max_attempts - 1:
                        raise

                    delay = min(
                        max_delay,
                        base_delay * (2 ** attempt)
                    )

                    delay = random.uniform(0, delay)

                    print(
                        f"Attempt {attempt + 1} failed. "
                        f"Retrying in {delay:.2f}s"
                    )

                    time.sleep(delay)

            raise RuntimeError("Unexpected retry state")

        return wrapper

    return decorator
