import asyncio
from typing import Protocol

RATE_LIMIT_STATUS_CODE = 429
DEFAULT_RETRY_AFTER_SECONDS = 60


class ErrorWithStatus(Protocol):
    status: int | None
    response: "ResponseWithStatus | None"


class ResponseWithStatus(Protocol):
    status_code: int | None
    status: int | None
    headers: dict[str, str]


def is_rate_limited(error: object) -> bool:
    status = getattr(error, "status", None)
    if status == RATE_LIMIT_STATUS_CODE:
        return True
    response = getattr(error, "response", None)
    if response is not None:
        status_code = getattr(response, "status_code", None) or getattr(
            response,
            "status",
            None,
        )
        if status_code == RATE_LIMIT_STATUS_CODE:
            return True
    return False


def get_retry_after(error: object) -> float:
    response = getattr(error, "response", None)
    if response is not None:
        headers = getattr(response, "headers", {})
        retry_after = headers.get("Retry-After") if headers else None
        if retry_after:
            try:
                return float(retry_after)
            except (ValueError, TypeError):
                pass
    return DEFAULT_RETRY_AFTER_SECONDS


async def wait_for_rate_limit(
    error: object,
    attempt: int,
    base_delay: int,
) -> None:
    retry_after = get_retry_after(error)
    delay = max(retry_after, base_delay * (2**attempt))
    print(f"Rate limited. Waiting {delay:.0f} seconds before retry...")
    await asyncio.sleep(delay)


def get_rate_limit_info(error: object) -> dict[str, object]:
    return {
        "is_rate_limited": is_rate_limited(error),
        "retry_after": get_retry_after(error),
        "status_code": getattr(error, "status", None),
    }
