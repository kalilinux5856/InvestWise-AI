"""Small in-process rate limiter for public, high-cost endpoints.

For a horizontally scaled deployment, replace this with a shared Redis-backed
limiter. Keeping the policy here avoids silently running without protection in
single-instance development and Docker deployments.
"""

from collections import defaultdict, deque
from time import monotonic

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send


class RateLimitMiddleware:
    """Limit requests by client IP and endpoint class."""

    AUTH_PATHS = {
        "/auth/register",
        "/auth/login",
        "/auth/login/send-otp",
        "/auth/login/verify-otp",
        "/auth/google/send-otp",
        "/auth/google/verify-otp",
        "/auth/resend-email-verification",
    }

    def __init__(self, app: ASGIApp) -> None:
        self.app = app
        self.requests: dict[tuple[str, str], deque[float]] = defaultdict(deque)

    @staticmethod
    def _policy(path: str) -> tuple[str, int, int] | None:
        if path in RateLimitMiddleware.AUTH_PATHS:
            return ("auth", 10, 15 * 60)
        if path.startswith("/ai/"):
            return ("ai", 20, 60)
        if path.startswith("/market/") or path.startswith("/technical/"):
            return ("market", 60, 60)
        return None

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        policy = self._policy(scope["path"])
        if policy is None:
            await self.app(scope, receive, send)
            return

        group, limit, window_seconds = policy
        client = scope.get("client")
        client_host = client[0] if client else "unknown"
        key = (client_host, group)
        now = monotonic()
        entries = self.requests[key]

        while entries and now - entries[0] >= window_seconds:
            entries.popleft()

        if len(entries) >= limit:
            retry_after = max(1, int(window_seconds - (now - entries[0])))

            async def limited_response(message: Message) -> None:
                if message["type"] == "http.response.start":
                    headers = MutableHeaders(scope=message)
                    headers["Retry-After"] = str(retry_after)
                    headers["Content-Type"] = "application/json"
                await send(message)

            await limited_response(
                {
                    "type": "http.response.start",
                    "status": 429,
                    "headers": [],
                }
            )
            await limited_response(
                {
                    "type": "http.response.body",
                    "body": b'{"detail":"Too many requests. Please try again later."}',
                }
            )
            return

        entries.append(now)
        await self.app(scope, receive, send)
