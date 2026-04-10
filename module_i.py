"""Type definitions and annotation helpers."""

from typing import (
    Any,
    Callable,
    Dict,
    Generic,
    List,
    Optional,
    Sequence,
    TypeVar,
    Union,
)


T = TypeVar("T")
HandlerType = Callable[..., Any]
MiddlewareType = Callable[[Dict[str, Any]], Dict[str, Any]]
HookType = Callable[[Any], None]


class Undefined:
    """Sentinel for distinguishing 'not provided' from None."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __bool__(self) -> bool:
        return False

    def __repr__(self) -> str:
        return "UNDEFINED"


UNDEFINED = Undefined()


class Box(Generic[T]):
    """Generic container for wrapping values with optional metadata."""

    def __init__(self, value: T, *, label: Optional[str] = None) -> None:
        self._value = value
        self.label = label

    @property
    def value(self) -> T:
        return self._value

    def map(self, fn: Callable[[T], Any]) -> "Box":
        return Box(fn(self._value), label=self.label)

    def unwrap(self) -> T:
        return self._value

    def __repr__(self) -> str:
        return f"Box({self._value!r}, label={self.label!r})"


class Result(Generic[T]):
    """Lightweight result type for operations that may fail."""

    def __init__(self, value: Optional[T] = None, error: Optional[str] = None) -> None:
        self._value = value
        self._error = error

    @property
    def ok(self) -> bool:
        return self._error is None

    @property
    def value(self) -> T:
        if not self.ok:
            raise ValueError(f"Result contains error: {self._error}")
        return self._value  # type: ignore

    @property
    def error(self) -> Optional[str]:
        return self._error

    @classmethod
    def success(cls, value: T) -> "Result[T]":
        return cls(value=value)

    @classmethod
    def failure(cls, error: str) -> "Result":
        return cls(error=error)
