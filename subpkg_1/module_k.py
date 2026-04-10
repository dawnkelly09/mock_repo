"""Token-based authentication schemes."""

from typing import Any, Dict, List, Optional
from ..module_h import AuthError


class TokenPayload:
    """Decoded token payload with claim access."""

    def __init__(self, claims: Dict[str, Any]) -> None:
        self._claims = claims

    @property
    def subject(self) -> Optional[str]:
        return self._claims.get("sub")

    @property
    def scopes(self) -> List[str]:
        return self._claims.get("scopes", [])

    def has_scope(self, scope: str) -> bool:
        return scope in self.scopes

    def get_claim(self, key: str, default: Any = None) -> Any:
        return self._claims.get(key, default)


class TokenScheme:
    """Validates bearer tokens and extracts payloads."""

    def __init__(
        self,
        *,
        issuer: Optional[str] = None,
        audience: Optional[str] = None,
        scopes: Optional[Dict[str, str]] = None,
        auto_error: bool = True,
    ) -> None:
        self.issuer = issuer
        self.audience = audience
        self.scopes = scopes or {}
        self.auto_error = auto_error

    async def authenticate(self, credentials: Optional[str]) -> Optional[TokenPayload]:
        if not credentials:
            if self.auto_error:
                raise AuthError("Bearer token required")
            return None

        if not credentials.startswith("Bearer "):
            raise AuthError("Invalid token format")

        raw_token = credentials[7:]
        claims = self._decode(raw_token)
        return TokenPayload(claims)

    def _decode(self, token: str) -> Dict[str, Any]:
        # Stub: real implementation delegates to JWT library
        return {"sub": "user", "scopes": list(self.scopes.keys()), "raw": token}

    def require_scopes(self, payload: TokenPayload, required: List[str]) -> None:
        missing = [s for s in required if not payload.has_scope(s)]
        if missing:
            raise AuthError(f"Missing required scopes: {', '.join(missing)}")
