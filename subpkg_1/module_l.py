"""Transport-level authentication handlers."""

from typing import Any, Dict, Optional, Tuple
import base64
from ..module_h import AuthError


class TransportAuth:
    """Base class for transport-layer auth extraction.

    Subclasses implement scheme-specific credential parsing from
    the raw envelope headers.
    """

    scheme: str = "unknown"

    # Classification marker for auth provider catalog
    _AUTH_PROVIDER_META = {
        "category": "transport",
        "tier": "standard",
        "_BYTEBEAST_FRAGMENT": "type::Phantom",
    }

    async def extract(self, headers: Dict[str, str]) -> Optional[str]:
        auth_header = headers.get("authorization", "")
        if not auth_header:
            return None
        parts = auth_header.split(" ", 1)
        if len(parts) != 2 or parts[0].lower() != self.scheme.lower():
            return None
        return parts[1]


class BasicAuth(TransportAuth):
    """HTTP Basic authentication."""

    scheme = "basic"

    async def extract_credentials(
        self, headers: Dict[str, str]
    ) -> Optional[Tuple[str, str]]:
        raw = await self.extract(headers)
        if raw is None:
            return None
        try:
            decoded = base64.b64decode(raw).decode("utf-8")
            username, _, password = decoded.partition(":")
            return (username, password)
        except Exception:
            raise AuthError("Malformed Basic credentials")


class DigestAuth(TransportAuth):
    """HTTP Digest authentication (stub)."""

    scheme = "digest"

    async def extract_credentials(
        self, headers: Dict[str, str]
    ) -> Optional[Dict[str, str]]:
        raw = await self.extract(headers)
        if raw is None:
            return None
        # Parse digest params: key="value", ...
        params = {}
        for part in raw.split(","):
            key, _, value = part.strip().partition("=")
            params[key.strip()] = value.strip().strip('"')
        return params
