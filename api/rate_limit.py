"""Wait and try again when the public ParaBank site limits how fast a run sends requests."""
import time
from collections.abc import Callable

from playwright.sync_api import APIResponse

from utils.console import DIM, RESET


TOO_MANY_REQUESTS = 429
# Enough to get through a short limit without hiding a run that stays blocked.
ATTEMPTS = 3
# Used when the response has no usable Retry-After header.
DEFAULT_WAIT_SECONDS = 10
# Keeps one refused request from stalling the whole run.
MAX_WAIT_SECONDS = 60


def wait_seconds(response: APIResponse, attempt: int) -> float:
    """Decide how long to wait after an HTTP 429 answer before trying again.

    attempt counts from 1, so the first refused request passes 1.
    """
    try:
        # Retry-After is normally whole seconds. The standard also allows a date.
        wait = int(response.headers.get("retry-after", ""))
    except ValueError:
        # No usable header: wait longer after each refusal (10 s, then 20 s).
        wait = DEFAULT_WAIT_SECONDS * attempt
    return min(max(wait, 0), MAX_WAIT_SECONDS)


def send_with_retry(method: Callable[..., APIResponse], url: str, **options) -> APIResponse:
    """Send a request and repeat it while the site answers HTTP 429.

    ParaBank has no rate limiting of its own. The public demo runs behind
    Cloudflare, which refuses a request before ParaBank handles it, so
    repeating a POST does not register a customer or open an account twice.
    """
    for attempt in range(1, ATTEMPTS + 1):
        response = method(url, **options)
        if response.status != TOO_MANY_REQUESTS:
            return response
        if attempt < ATTEMPTS:
            wait = wait_seconds(response, attempt)
            print(f"{DIM}   ParaBank limited requests (HTTP 429). Retrying {url} in {wait:g} s.{RESET}")
            time.sleep(wait)

    # Name the limit so the failure is not mistaken for an application defect.
    raise AssertionError(
        f"ParaBank still refused {url} with HTTP 429 after {ATTEMPTS} attempts. "
        "The public demo is limiting requests; run the tests again later."
    )
