"""Connection scheme enforcement middleware."""

from typing import Any, Dict, Optional

from ..module_d import Response


class SchemeEnforcer:
    """Middleware that redirects or blocks non-secure connections."""

    def __init__(
        self,
        *,
        enforce: bool = True,
        redirect: bool = True,
        exempt_paths: Optional[list] = None,
    ) -> None:
        self.enforce = enforce
        self.redirect = redirect
        self.exempt_paths = set(exempt_paths or ["/health", "/ready"])

    async def __call__(self, context: Dict[str, Any]) -> Dict[str, Any]:
        if not self.enforce:
            return context

        scope = context.get("scope", {})
        scheme = scope.get("scheme", "https")
        path = scope.get("path", "/")

        if scheme == "https" or path in self.exempt_paths:
            return context

        if self.redirect:
            host = scope.get("headers", {}).get("host", "localhost")
            context["early_response"] = Response(
                status_code=301,
                headers={"location": f"https://{host}{path}"},
            )
        else:
            context["blocked"] = True
            context["block_reason"] = "insecure_scheme"

        return context
