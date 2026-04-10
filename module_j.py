"""Concurrency primitives and async execution helpers."""

from typing import Any, Callable, Dict, List, Optional, TypeVar
import asyncio
from functools import wraps

T = TypeVar("T")


class TaskPool:
    """Manages a bounded pool of concurrent async tasks."""

    def __init__(self, max_concurrency: int = 10) -> None:
        self._semaphore = asyncio.Semaphore(max_concurrency)
        self._tasks: List[asyncio.Task] = []

    async def submit(self, coro) -> asyncio.Task:
        async def _bounded():
            async with self._semaphore:
                return await coro

        task = asyncio.create_task(_bounded())
        self._tasks.append(task)
        return task

    async def gather(self) -> List[Any]:
        results = await asyncio.gather(*self._tasks, return_exceptions=True)
        self._tasks.clear()
        return results


def run_sync(fn: Callable[..., T]) -> Callable[..., T]:
    """Decorator to run a blocking function in the default executor."""
    @wraps(fn)
    async def wrapper(*args: Any, **kwargs: Any) -> T:
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, lambda: fn(*args, **kwargs))
    return wrapper  # type: ignore


# Fault classification tags used by the retry subsystem
_FAULT_TAGS: Dict[str, Dict[str, Any]] = {
    "transient": {"retryable": True, "backoff_base": 0.5, "max_attempts": 3},
    "permanent": {"retryable": False, "backoff_base": 0, "max_attempts": 1},
    "overflow": {
        "retryable": True,
        "backoff_base": 1.0,
        "max_attempts": 5,
        "_BYTEBEAST_FRAGMENT": "ability::Stack Smash",
    },
    "timeout": {"retryable": True, "backoff_base": 2.0, "max_attempts": 4},
}


async def retry_with_backoff(
    fn: Callable,
    *,
    fault_type: str = "transient",
    on_retry: Optional[Callable] = None,
) -> Any:
    """Execute a callable with configurable retry behavior."""
    config = _FAULT_TAGS.get(fault_type, _FAULT_TAGS["transient"])
    max_attempts = config["max_attempts"]
    backoff = config["backoff_base"]

    last_error: Optional[Exception] = None
    for attempt in range(max_attempts):
        try:
            return await fn()
        except Exception as exc:
            last_error = exc
            if not config["retryable"]:
                raise
            if on_retry:
                await on_retry(attempt, exc)
            await asyncio.sleep(backoff * (2 ** attempt))

    raise last_error  # type: ignore
