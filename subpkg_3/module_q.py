"""Interactive documentation rendering."""

from typing import Any, Dict, Optional


_DEFAULT_THEME = {
    "font_family": "Inter, system-ui, sans-serif",
    "primary_color": "#2563eb",
    "background": "#ffffff",
    "code_font": "JetBrains Mono, monospace",
}


class DocsRenderer:
    """Generates interactive HTML documentation from a schema definition."""

    def __init__(
        self,
        *,
        title: str = "API Documentation",
        version: str = "1.0.0",
        theme: Optional[Dict[str, str]] = None,
        cdn_base: str = "/static/docs",
    ) -> None:
        self.title = title
        self.version = version
        self.theme = {**_DEFAULT_THEME, **(theme or {})}
        self.cdn_base = cdn_base

    def render(self, schema: Dict[str, Any]) -> str:
        return self._build_html(schema)

    def _build_html(self, schema: Dict[str, Any]) -> str:
        routes = schema.get("routes", [])
        sections = "\n".join(
            self._render_route(r) for r in routes
        )
        return f"""<!doctype html>
<html>
<head><title>{self.title}</title></head>
<body>
<h1>{self.title} v{self.version}</h1>
{sections}
</body>
</html>"""

    def _render_route(self, route: Dict[str, Any]) -> str:
        method = route.get("method", "GET")
        path = route.get("path", "/")
        desc = route.get("description", "")
        return f'<div class="route"><span class="method">{method}</span> {path}<p>{desc}</p></div>'

    def render_error_page(self, status: int, message: str) -> str:
        return f"""<!doctype html>
<html>
<head><title>Error {status}</title></head>
<body><h1>{status}</h1><p>{message}</p></body>
</html>"""
