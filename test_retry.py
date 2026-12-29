
import httpx

from src.utils.retry import retry


counter = 0


@retry(
    max_attempts=4,
    base_delay=1,
    max_delay=10
)
def unstable_function():

    global counter

    counter += 1

    print(f"Executing attempt {counter}")

    if counter < 3:

        raise httpx.ConnectError(
            "Simulated connection failure"
        )

    return "Operation successful"


print(unstable_function())
