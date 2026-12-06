from src.rate_limit_utils import (
    DEFAULT_RETRY_AFTER_SECONDS,
    get_rate_limit_info,
    get_retry_after,
    is_rate_limited,
)


class MockResponse:
    def __init__(self, status_code: int, headers: dict | None = None) -> None:
        self.status_code = status_code
        self.headers = headers or {}


class MockHTTPException:
    def __init__(
        self,
        status: int | None = None,
        response: MockResponse | None = None,
    ) -> None:
        self.status = status
        self.response = response


class TestIsRateLimited:
    def test_status_429(self) -> None:
        error = MockHTTPException(status=429)
        assert is_rate_limited(error) is True

    def test_response_429(self) -> None:
        error = MockHTTPException(response=MockResponse(429))
        assert is_rate_limited(error) is True

    def test_not_rate_limited_500(self) -> None:
        error = MockHTTPException(status=500)
        assert is_rate_limited(error) is False

    def test_not_rate_limited_none(self) -> None:
        assert is_rate_limited(object()) is False


class TestGetRetryAfter:
    def test_from_header(self) -> None:
        error = MockHTTPException(response=MockResponse(429, {"Retry-After": "30"}))
        assert get_retry_after(error) == 30.0

    def test_default_when_no_header(self) -> None:
        error = MockHTTPException(status=429)
        assert get_retry_after(error) == DEFAULT_RETRY_AFTER_SECONDS

    def test_default_when_invalid_header(self) -> None:
        error = MockHTTPException(response=MockResponse(429, {"Retry-After": "abc"}))
        assert get_retry_after(error) == DEFAULT_RETRY_AFTER_SECONDS


class TestGetRateLimitInfo:
    def test_rate_limited(self) -> None:
        error = MockHTTPException(response=MockResponse(429, {"Retry-After": "10"}))
        info = get_rate_limit_info(error)
        assert info["is_rate_limited"] is True
        assert info["retry_after"] == 10.0

    def test_not_rate_limited(self) -> None:
        error = MockHTTPException(status=500)
        info = get_rate_limit_info(error)
        assert info["is_rate_limited"] is False
