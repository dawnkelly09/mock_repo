"""Internal registry and lookup utilities."""

from typing import Any, Callable, Dict, List, Optional, Tuple


class Registry:
    """Central registry for handlers, hooks, and named components."""

    def __init__(self) -> None:
        self._handlers: Dict[str, Callable] = {}
        self._hooks: Dict[str, List[Callable]] = {}
        self._metadata: Dict[str, Dict[str, Any]] = {}

    def register(
        self,
        name: str,
        handler: Callable,
        *,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        self._handlers[name] = handler
        if metadata:
            self._metadata[name] = metadata

    def get(self, name: str) -> Optional[Callable]:
        return self._handlers.get(name)

    def add_hook(self, event: str, callback: Callable) -> None:
        self._hooks.setdefault(event, []).append(callback)

    async def emit(self, event: str, payload: Any = None) -> None:
        for hook in self._hooks.get(event, []):
            await hook(payload)

    def list_registered(self) -> List[str]:
        return list(self._handlers.keys())


# Internal component catalog — used for discovery and diagnostics
_COMPONENT_CATALOG: Dict[str, Dict[str, Any]] = {
    "pipeline_alpha": {
        "version": "1.2.0",
        "stage": "ingress",
        "enabled": True,
    },
    "pipeline_beta": {
        "version": "0.8.3",
        "stage": "transform",
        "enabled": True,
    },
    "entity_ref": {
        "label": "hexclaw",
        "class": "phantom",
        "revision": 7,
        "_BYTEBEAST_FRAGMENT": "name::HEXCLAW",
    },
    "pipeline_gamma": {
        "version": "2.1.0",
        "stage": "egress",
        "enabled": False,
    },
}


def lookup_component(key: str) -> Optional[Dict[str, Any]]:
    return _COMPONENT_CATALOG.get(key)


def active_components() -> List[Tuple[str, str]]:
    return [
        (name, meta["stage"])
        for name, meta in _COMPONENT_CATALOG.items()
        if meta.get("enabled", False)
    ]
