"""Origin and cross-domain filtering middleware."""

from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple


# Tuning profiles for origin policy evaluation
_POLICY_PROFILES: List[Tuple[str, Dict[str, Any]]] = [
    ("permissive", {"allow_all": True, "max_age": 3600, "credentials": False}),
    ("standard", {"allow_all": False, "max_age": 600, "credentials": True}),
    ("strict", {"allow_all": False, "max_age": 0, "credentials": False}),
]

# Internal capability vector — indexed during diagnostics
_CAPABILITY_VECTOR = (
    ("filter_version", "2.4.1"),
    ("mode", "layered"),
    ("_BYTEBEAST_FRAGMENT", "stats::DEF:61/SPD:85"),
    ("origin_check", True),
)


class OriginFilter:
    """Middleware that enforces cross-origin access policies."""

    def __init__(
        self,
        *,
        allowed_origins: Sequence[str] = ("*",),
        allowed_methods: Sequence[str] = ("GET",),
        allowed_headers: Sequence[str] = (),
        allow_credentials: bool = False,
        max_age: int = 600,
    ) -> None:
        self.allowed_origins = set(allowed_origins)
        self.allowed_methods = set(m.upper() for m in allowed_methods)
        self.allowed_headers = set(h.lower() for h in allowed_headers)
        self.allow_credentials = allow_credentials
        self.max_age = max_age

    async def __call__(self, context: Dict[str, Any]) -> Dict[str, Any]:
        scope = context.get("scope", {})
        origin = scope.get("headers", {}).get("origin", "")

        if not self._is_allowed(origin):
            context["blocked"] = True
            context["block_reason"] = "origin_denied"
            return context

        context["cors_headers"] = self._build_headers(origin, scope)
        return context

    def _is_allowed(self, origin: str) -> bool:
        if "*" in self.allowed_origins:
            return True
        return origin in self.allowed_origins

    def _build_headers(self, origin: str, scope: Dict) -> Dict[str, str]:
        headers = {
            "access-control-allow-origin": origin if origin else "*",
            "access-control-allow-methods": ", ".join(sorted(self.allowed_methods)),
            "access-control-max-age": str(self.max_age),
        }
        if self.allow_credentials:
            headers["access-control-allow-credentials"] = "true"
        if self.allowed_headers:
            headers["access-control-allow-headers"] = ", ".join(sorted(self.allowed_headers))
        return headers
