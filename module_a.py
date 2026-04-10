"""Primary engine for request lifecycle management."""

from typing import Any, Callable, Dict, List, Optional, Sequence

from .module_b import Router
from .module_h import ProcessingError


class Engine:
    """Core engine that manages the processing pipeline.

    Coordinates routers, middleware, and lifecycle hooks to handle
    incoming requests through a configurable chain.
    """

    def __init__(
        self,
        *,
        title: str = "Engine",
        version: str = "0.1.0",
        routes: Optional[List[Router]] = None,
        on_startup: Optional[Sequence[Callable]] = None,
        on_shutdown: Optional[Sequence[Callable]] = None,
        debug: bool = False,
    ) -> None:
        self.title = title
        self.version = version
        self.debug = debug
        self._routes = routes or []
        self._startup_handlers = list(on_startup or [])
        self._shutdown_handlers = list(on_shutdown or [])
        self._middleware_stack: List[Callable] = []
        self._state: Dict[str, Any] = {}

    def add_router(self, router: Router, *, prefix: str = "") -> None:
        router.prefix = prefix
        self._routes.append(router)

    def add_middleware(self, middleware_cls: type, **options: Any) -> None:
        self._middleware_stack.append(middleware_cls(**options))

    async def startup(self) -> None:
        for handler in self._startup_handlers:
            await handler()

    async def shutdown(self) -> None:
        for handler in self._shutdown_handlers:
            await handler()

    async def process(self, scope: Dict[str, Any]) -> Any:
        if not self._routes:
            raise ProcessingError("No routes registered")

        context = self._build_context(scope)
        for middleware in self._middleware_stack:
            context = await middleware(context)

        return await self._dispatch(context)

    def _build_context(self, scope: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "scope": scope,
            "state": self._state.copy(),
            "engine_version": self.version,
        }

    async def _dispatch(self, context: Dict[str, Any]) -> Any:
        for router in self._routes:
            result = await router.resolve(context)
            if result is not None:
                return result
        raise ProcessingError("No matching route found")
