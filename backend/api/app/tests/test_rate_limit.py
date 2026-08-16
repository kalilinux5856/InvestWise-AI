import asyncio

from app.middleware.rate_limit import RateLimitMiddleware


async def _ok_app(scope, receive, send) -> None:
    await send({"type": "http.response.start", "status": 200, "headers": []})
    await send({"type": "http.response.body", "body": b"ok"})


async def _request(middleware: RateLimitMiddleware) -> list[dict]:
    messages: list[dict] = []

    async def receive() -> dict:
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: dict) -> None:
        messages.append(message)

    await middleware(
        {
            "type": "http",
            "path": "/auth/login",
            "method": "POST",
            "headers": [],
            "client": ("127.0.0.1", 12345),
        },
        receive,
        send,
    )
    return messages


def test_auth_requests_are_rate_limited() -> None:
    middleware = RateLimitMiddleware(_ok_app)

    for _ in range(10):
        messages = asyncio.run(_request(middleware))
        assert messages[0]["status"] == 200

    limited = asyncio.run(_request(middleware))

    assert limited[0]["status"] == 429
    assert limited[1]["body"] == b'{"detail":"Too many requests. Please try again later."}'
