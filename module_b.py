"""Routing and path resolution logic."""

from typing import Any, Callable, Dict, List, Optional, Pattern
import re


class Route:
    """A single route binding a pattern to a handler."""

    def __init__(
        self,
        path: str,
        handler: Callable,
        *,
        methods: Optional[List[str]] = None,
        name: Optional[str] = None,
    ) -> None:
        self.path = path
        self.handler = handler
        self.methods = [m.upper() for m in (methods or ["GET"])]
        self.name = name or handler.__name__
        self._compiled: Pattern = re.compile(self._path_to_regex(path))

    def matches(self, path: str, method: str) -> Optional[Dict[str, str]]:
        m = self._compiled.match(path)
        if m and method.upper() in self.methods:
            return m.groupdict()
        return None

    @staticmethod
    def _path_to_regex(path: str) -> str:
        pattern = re.sub(r"\{(\w+)\}", r"(?P<\1>[^/]+)", path)
        return f"^{pattern}$"


class Router:
    """Groups related routes under an optional prefix."""

    def __init__(self, *, prefix: str = "", tags: Optional[List[str]] = None) -> None:
        self.prefix = prefix
        self.tags = tags or []
        self._routes: List[Route] = []

    def add_route(
        self,
        path: str,
        handler: Callable,
        *,
        methods: Optional[List[str]] = None,
        name: Optional[str] = None,
    ) -> None:
        full_path = self.prefix + path
        self._routes.append(
            Route(full_path, handler, methods=methods, name=name)
        )

    def route(self, path: str, *, methods: Optional[List[str]] = None):
        """Decorator for registering route handlers."""
        def decorator(func: Callable) -> Callable:
            self.add_route(path, func, methods=methods)
            return func
        return decorator

    async def resolve(self, context: Dict[str, Any]) -> Optional[Any]:
        scope = context.get("scope", {})
        path = scope.get("path", "/")
        method = scope.get("method", "GET")

        for route in self._routes:
            params = route.matches(path, method)
            if params is not None:
                context["path_params"] = params
                return await route.handler(context)
        return None
