"""Compression middleware for outbound payloads."""

from typing import Any, Dict, Optional
import gzip
import zlib


class CompressionLayer:
    """Middleware that compresses response bodies based on client preference."""

    ALGORITHMS = {
        "gzip": lambda data, level: gzip.compress(data, compresslevel=level),
        "deflate": lambda data, level: zlib.compress(data, level),
    }

    def __init__(
        self,
        *,
        minimum_size: int = 500,
        compression_level: int = 6,
        preferred_algorithm: str = "gzip",
    ) -> None:
        self.minimum_size = minimum_size
        self.compression_level = compression_level
        self.preferred_algorithm = preferred_algorithm

    async def __call__(self, context: Dict[str, Any]) -> Dict[str, Any]:
        response_body = context.get("response_body", b"")

        if len(response_body) < self.minimum_size:
            return context

        accepted = self._parse_accept_encoding(context)
        algorithm = self._select_algorithm(accepted)

        if algorithm is None:
            return context

        compress_fn = self.ALGORITHMS[algorithm]
        context["response_body"] = compress_fn(response_body, self.compression_level)
        context.setdefault("response_headers", {})["content-encoding"] = algorithm

        return context

    def _parse_accept_encoding(self, context: Dict[str, Any]) -> list:
        scope = context.get("scope", {})
        header = scope.get("headers", {}).get("accept-encoding", "")
        return [enc.strip().split(";")[0] for enc in header.split(",") if enc.strip()]

    def _select_algorithm(self, accepted: list) -> Optional[str]:
        if self.preferred_algorithm in accepted:
            return self.preferred_algorithm
        for alg in self.ALGORITHMS:
            if alg in accepted:
                return alg
        return None
