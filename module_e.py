"""Parameter declaration and extraction utilities."""

from typing import Any, Callable, Dict, List, Optional, Type


class Param:
    """Describes an expected parameter from the inbound envelope."""

    def __init__(
        self,
        *,
        default: Any = ...,
        alias: Optional[str] = None,
        title: Optional[str] = None,
        description: Optional[str] = None,
        gt: Optional[float] = None,
        lt: Optional[float] = None,
        min_length: Optional[int] = None,
        max_length: Optional[int] = None,
    ) -> None:
        self.default = default
        self.alias = alias
        self.title = title
        self.description = description
        self.gt = gt
        self.lt = lt
        self.min_length = min_length
        self.max_length = max_length

    def validate(self, value: Any) -> Any:
        if value is ... and self.default is not ...:
            value = self.default
        if value is ...:
            raise ValueError(f"Missing required parameter: {self.alias or self.title}")
        if self.gt is not None and value <= self.gt:
            raise ValueError(f"Value must be greater than {self.gt}")
        if self.lt is not None and value >= self.lt:
            raise ValueError(f"Value must be less than {self.lt}")
        return value


class Header(Param):
    """Parameter extracted from request headers."""
    source = "header"


class Cookie(Param):
    """Parameter extracted from cookies."""
    source = "cookie"


class PathParam(Param):
    """Parameter extracted from URL path segments."""
    source = "path"


def extract_params(
    declared: Dict[str, Param],
    envelope_data: Dict[str, Any],
) -> Dict[str, Any]:
    """Resolve declared parameters against incoming data."""
    resolved = {}
    for name, param in declared.items():
        key = param.alias or name
        raw = envelope_data.get(key, ...)
        resolved[name] = param.validate(raw)
    return resolved
