"""Vercel serverless ASGI entrypoint with rewrite-path restoration."""
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlencode

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.main import app  # noqa: E402


class _VercelPathFixMiddleware:
    """Restores original request path when Vercel rewrites /api/* to /api/index?__path=..."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            qs_bytes = scope.get("query_string", b"")
            if b"__path=" in qs_bytes:
                pairs = parse_qsl(qs_bytes.decode("latin-1"), keep_blank_values=True)
                restored_path = None
                kept = []
                for k, v in pairs:
                    if k == "__path" and restored_path is None:
                        restored_path = v
                    else:
                        kept.append((k, v))
                scope = dict(scope)
                scope["query_string"] = urlencode(kept).encode("latin-1")
                if restored_path and scope.get("path") != restored_path:
                    scope["path"] = restored_path
                    scope["raw_path"] = restored_path.encode("latin-1")
        await self.app(scope, receive, send)


app.add_middleware(_VercelPathFixMiddleware)
