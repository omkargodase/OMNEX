import json
import logging
import re
import time
from uuid import uuid4

from starlette.types import ASGIApp, Message, Receive, Scope, Send

TRACE_HEADER = b"x-trace-id"
_TRACE_ID_PATTERN = re.compile(rb"[A-Za-z0-9._-]{1,128}\Z")
_logger = logging.getLogger("omnex.request")
_logger.setLevel(logging.INFO)
if not _logger.handlers:
    _handler = logging.StreamHandler()
    _handler.setFormatter(logging.Formatter("%(message)s"))
    _logger.addHandler(_handler)
_logger.propagate = False


class RequestTracingMiddleware:
    """Propagate a safe trace ID and emit structured metadata for each HTTP request."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        supplied_ids = [
            value
            for name, value in scope.get("headers", [])
            if name.lower() == TRACE_HEADER
        ]
        candidate = supplied_ids[0] if len(supplied_ids) == 1 else b""
        trace_id = (
            candidate.decode("ascii")
            if _TRACE_ID_PATTERN.fullmatch(candidate)
            else str(uuid4())
        )
        scope.setdefault("state", {})["trace_id"] = trace_id
        started_at = time.perf_counter()
        status_code = 500

        async def send_with_trace(message: Message) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = message["status"]
                headers = [
                    (name, value)
                    for name, value in message.get("headers", [])
                    if name.lower() != TRACE_HEADER
                ]
                headers.append((TRACE_HEADER, trace_id.encode("ascii")))
                message = {**message, "headers": headers}
            await send(message)

        try:
            await self.app(scope, receive, send_with_trace)
        finally:
            fields = {
                "event": "http_request_completed",
                "trace_id": trace_id,
                "http_method": scope.get("method", ""),
                "http_path": scope.get("path", ""),
                "http_status_code": status_code,
                "duration_ms": round((time.perf_counter() - started_at) * 1000, 3),
            }
            _logger.info(
                json.dumps(fields, separators=(",", ":")),
                extra={key: value for key, value in fields.items() if key != "event"},
            )
