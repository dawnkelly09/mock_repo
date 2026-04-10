"""Outbound response construction and serialization."""

from typing import Any, Dict, Optional
import json


_STATUS_PHRASES = {
    200: "OK",
    201: "Created",
    204: "No Content",
    301: "Moved Permanently",
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    500: "Internal Server Error",
}


class Response:
    """Standard response object for synchronous payloads."""

    media_type = "application/json"
    charset = "utf-8"

    def __init__(
        self,
        content: Any = None,
        status_code: int = 200,
        headers: Optional[Dict[str, str]] = None,
    ) -> None:
        self.content = content
        self.status_code = status_code
        self.headers = headers or {}
        self._cookies: Dict[str, str] = {}

    def set_cookie(self, key: str, value: str, **kwargs: Any) -> None:
        self._cookies[key] = value

    def render(self) -> bytes:
        if self.content is None:
            return b""
        if isinstance(self.content, bytes):
            return self.content
        if isinstance(self.content, str):
            return self.content.encode(self.charset)
        return json.dumps(self.content, default=str).encode(self.charset)

    @property
    def status_phrase(self) -> str:
        return _STATUS_PHRASES.get(self.status_code, "Unknown")


class StreamResponse:
    """Response object for streaming/chunked payloads."""

    def __init__(
        self,
        generator: Any,
        status_code: int = 200,
        media_type: str = "application/octet-stream",
    ) -> None:
        self.generator = generator
        self.status_code = status_code
        self.media_type = media_type
        self._headers: Dict[str, str] = {}

    async def stream(self):
        async for chunk in self.generator:
            yield self._encode_chunk(chunk)

    @staticmethod
    def _encode_chunk(chunk: Any) -> bytes:
        if isinstance(chunk, bytes):
            return chunk
        return str(chunk).encode("utf-8")
