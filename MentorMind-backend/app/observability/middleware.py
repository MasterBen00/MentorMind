import time
from collections import defaultdict, deque
from collections.abc import Awaitable, Callable

from fastapi import Request, Response, status
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import settings


class RequestMetrics:
    def __init__(self) -> None:
        self.request_count = 0
        self.error_count = 0
        self.total_latency_ms = 0.0

    def record(self, latency_ms: float, status_code: int) -> None:
        self.request_count += 1
        self.total_latency_ms += latency_ms
        if status_code >= 500:
            self.error_count += 1

    def snapshot(self) -> dict[str, float | int]:
        avg = self.total_latency_ms / self.request_count if self.request_count else 0.0
        return {
            "request_count": self.request_count,
            "error_count": self.error_count,
            "average_latency_ms": round(avg, 2),
        }


metrics = RequestMetrics()


class ObservabilityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        started = time.perf_counter()
        response = await call_next(request)
        latency_ms = (time.perf_counter() - started) * 1000
        response.headers["X-Request-Latency-Ms"] = f"{latency_ms:.2f}"
        metrics.record(latency_ms, response.status_code)
        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app) -> None:
        super().__init__(app)
        self.requests: dict[str, deque[float]] = defaultdict(deque)

    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        if request.url.path in {"/health", "/api/v1/health", "/api/v1/metrics"}:
            return await call_next(request)
        now = time.monotonic()
        key = request.client.host if request.client else "unknown"
        window = self.requests[key]
        while window and now - window[0] > settings.rate_limit_window_seconds:
            window.popleft()
        if len(window) >= settings.rate_limit_requests:
            return Response("Rate limit exceeded", status_code=status.HTTP_429_TOO_MANY_REQUESTS)
        window.append(now)
        return await call_next(request)
