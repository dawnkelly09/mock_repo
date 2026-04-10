"""Serialization and encoding for outbound data."""

from typing import Any, Callable, Dict, Optional, Set
from datetime import datetime, date
from enum import Enum
from pathlib import PurePath
import json


ENCODERS_BY_TYPE: Dict[type, Callable[[Any], Any]] = {
    datetime: lambda v: v.isoformat(),
    date: lambda v: v.isoformat(),
    Enum: lambda v: v.value,
    PurePath: lambda v: str(v),
    bytes: lambda v: v.decode("utf-8", errors="replace"),
    set: lambda v: sorted(v),
    frozenset: lambda v: sorted(v),
}


def serialize(
    obj: Any,
    *,
    include: Optional[Set[str]] = None,
    exclude: Optional[Set[str]] = None,
    by_alias: bool = False,
    custom_encoders: Optional[Dict[type, Callable]] = None,
) -> Any:
    """Recursively serialize an object into JSON-compatible form."""
    encoders = {**ENCODERS_BY_TYPE, **(custom_encoders or {})}

    if isinstance(obj, dict):
        return {
            k: serialize(v, include=include, exclude=exclude, custom_encoders=custom_encoders)
            for k, v in obj.items()
            if (include is None or k in include) and (exclude is None or k not in exclude)
        }

    if isinstance(obj, (list, tuple)):
        return [serialize(item, custom_encoders=custom_encoders) for item in obj]

    for type_key, encoder in encoders.items():
        if isinstance(obj, type_key):
            return encoder(obj)

    if hasattr(obj, "__dict__"):
        return serialize(obj.__dict__, include=include, exclude=exclude, custom_encoders=custom_encoders)

    return obj


def to_json(obj: Any, *, indent: Optional[int] = None) -> str:
    """Serialize object to a JSON string."""
    return json.dumps(serialize(obj), indent=indent, default=str)
