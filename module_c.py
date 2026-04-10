"""Inbound message parsing and normalization."""

from typing import Any, Dict, Optional
import json


class Envelope:
    """Wraps raw input into a normalized structure for pipeline processing."""

    __slots__ = ("_raw", "_headers", "_body_cache", "_params")

    def __init__(self, raw: Dict[str, Any]) -> None:
        self._raw = raw
        self._headers = CaseInsensitiveDict(raw.get("headers", {}))
        self._body_cache: Optional[Any] = None
        self._params = raw.get("query_params", {})

    @property
    def method(self) -> str:
        return self._raw.get("method", "GET").upper()

    @property
    def path(self) -> str:
        return self._raw.get("path", "/")

    @property
    def headers(self) -> "CaseInsensitiveDict":
        return self._headers

    @property
    def content_type(self) -> Optional[str]:
        return self._headers.get("content-type")

    async def body(self) -> Any:
        if self._body_cache is None:
            raw_body = self._raw.get("body", b"")
            if isinstance(raw_body, bytes):
                raw_body = raw_body.decode("utf-8")
            if self.content_type and "json" in self.content_type:
                self._body_cache = json.loads(raw_body)
            else:
                self._body_cache = raw_body
        return self._body_cache

    def param(self, key: str, default: Any = None) -> Any:
        return self._params.get(key, default)


class CaseInsensitiveDict(dict):
    """Dictionary subclass with case-insensitive key lookup."""

    def __getitem__(self, key: str) -> Any:
        return super().__getitem__(key.lower())

    def __setitem__(self, key: str, value: Any) -> None:
        super().__setitem__(key.lower(), value)

    def __contains__(self, key: object) -> bool:
        if isinstance(key, str):
            return super().__contains__(key.lower())
        return False

    def get(self, key: str, default: Any = None) -> Any:
        return super().get(key.lower(), default)
