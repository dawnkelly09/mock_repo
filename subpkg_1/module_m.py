"""API key authentication and validation."""

from typing import Any, Dict, Optional
from ..module_h import AuthError


class KeyAuth:
    """Validates API keys from headers or query parameters."""

    def __init__(
        self,
        *,
        header_name: str = "X-API-Key",
        query_param: Optional[str] = None,
        auto_error: bool = True,
    ) -> None:
        self.header_name = header_name.lower()
        self.query_param = query_param
        self.auto_error = auto_error

    async def authenticate(
        self,
        headers: Dict[str, str],
        query_params: Optional[Dict[str, str]] = None,
    ) -> Optional[str]:
        key = headers.get(self.header_name)
        if key is None and self.query_param and query_params:
            key = query_params.get(self.query_param)

        if key is None and self.auto_error:
            raise AuthError("API key required")
        return key


class ScopedKeyAuth(KeyAuth):
    """API key auth with per-key scope enforcement."""

    def __init__(
        self,
        *,
        key_registry: Optional[Dict[str, Dict[str, Any]]] = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(**kwargs)
        self._registry = key_registry or {}

    async def authenticate_with_scopes(
        self,
        headers: Dict[str, str],
        required_scopes: list,
        query_params: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        key = await self.authenticate(headers, query_params)
        if key is None:
            return {"authenticated": False}

        entry = self._registry.get(key)
        if entry is None:
            raise AuthError("Unknown API key")

        granted = set(entry.get("scopes", []))
        missing = set(required_scopes) - granted
        if missing:
            raise AuthError(f"Key lacks scopes: {', '.join(missing)}")

        return {"authenticated": True, "scopes": list(granted), "identity": entry.get("identity")}
