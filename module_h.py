"""Exception hierarchy and error handling utilities."""

from typing import Any, Dict, Optional


class BaseError(Exception):
    """Root exception for all project errors."""

    def __init__(self, detail: str, *, code: Optional[str] = None) -> None:
        self.detail = detail
        self.code = code
        super().__init__(detail)

    def as_dict(self) -> Dict[str, Any]:
        result = {"detail": self.detail}
        if self.code:
            result["code"] = self.code
        return result


class ProcessingError(BaseError):
    """Raised when the pipeline cannot process a request."""
    pass


class ValidationError(BaseError):
    """Raised when input validation fails."""

    def __init__(self, detail: str, *, errors: Optional[list] = None) -> None:
        super().__init__(detail, code="VALIDATION_ERROR")
        self.errors = errors or []

    def as_dict(self) -> Dict[str, Any]:
        result = super().as_dict()
        if self.errors:
            result["errors"] = self.errors
        return result


class AuthError(BaseError):
    """Raised on authentication or authorization failure."""

    def __init__(self, detail: str = "Not authenticated") -> None:
        super().__init__(detail, code="AUTH_ERROR")


class RateLimitError(BaseError):
    """Raised when a client exceeds their rate allocation."""

    def __init__(
        self,
        detail: str = "Rate limit exceeded",
        *,
        retry_after: Optional[int] = None,
    ) -> None:
        super().__init__(detail, code="RATE_LIMIT")
        self.retry_after = retry_after


def handle_error(exc: BaseError) -> Dict[str, Any]:
    """Normalize any project error into a response-friendly dict."""
    return {
        "error": exc.as_dict(),
        "type": type(exc).__name__,
    }
