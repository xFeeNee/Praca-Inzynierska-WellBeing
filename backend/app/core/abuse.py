import asyncio
import ipaddress
import time
from collections import deque
from collections.abc import Awaitable, Callable

from fastapi import HTTPException, status


def get_client_ip(peer: str | None, forwarded_for: str | None, trusted_proxies: tuple[str, ...]) -> str:
    """Use X-Forwarded-For only when the TCP peer is explicitly trusted."""
    if not peer:
        return "unknown"
    try:
        peer_ip = ipaddress.ip_address(peer)
    except ValueError:
        return peer
    trusted = set()
    for address in trusted_proxies:
        try:
            trusted.add(ipaddress.ip_address(address.strip()))
        except ValueError:
            continue
    if peer_ip not in trusted or not forwarded_for:
        return str(peer_ip)
    # Mikrus' proxy supplies the originating address. Reject ambiguous chains;
    # configure the actual trusted proxy hop before relying on this value.
    if "," in forwarded_for:
        return str(peer_ip)
    try:
        return str(ipaddress.ip_address(forwarded_for.strip()))
    except ValueError:
        return str(peer_ip)


class AbuseLimiter:
    """Small per-process guard for a low-traffic thesis deployment.

    Counters are memory-only and disappear on restart. This is not a distributed
    rate limiter and must be paired with provider spending limits.
    """

    def __init__(self, requests_per_minute: int = 8, max_concurrent: int = 2) -> None:
        self.requests_per_minute = requests_per_minute
        self.max_concurrent = max_concurrent
        self._requests: dict[str, deque[float]] = {}
        self._active = 0
        self._lock = asyncio.Lock()

    async def analyze(self, client_ip: str, operation: Callable[[], Awaitable[object]]):
        now = time.monotonic()
        async with self._lock:
            requests = self._requests.setdefault(client_ip, deque())
            while requests and now - requests[0] >= 60:
                requests.popleft()
            if len(requests) >= self.requests_per_minute:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Za dużo żądań. Spróbuj ponownie za chwilę.",
                    headers={"Retry-After": "60"},
                )
            if self._active >= self.max_concurrent:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Serwis aktualnie niedostępny, spróbuj później",
                    headers={"Retry-After": "10"},
                )
            requests.append(now)
            self._active += 1
            if len(self._requests) > 2048:
                stale_before = now - 60
                self._requests = {
                    ip: hits for ip, hits in self._requests.items()
                    if hits and hits[-1] >= stale_before
                }

        try:
            return await operation()
        finally:
            async with self._lock:
                self._active -= 1


class RequestBodyLimitMiddleware:
    """Reject oversized analysis payloads before JSON parsing allocates them."""

    def __init__(self, app, max_bytes: int = 64 * 1024) -> None:
        self.app = app
        self.max_bytes = max_bytes

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http" or scope["method"] != "POST" or scope["path"] != "/api/analyze":
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        try:
            content_length = int(headers.get(b"content-length", b"0"))
        except ValueError:
            content_length = 0
        if content_length > self.max_bytes:
            await self._reject(send)
            return

        body_messages = []
        size = 0
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            size += len(message.get("body", b""))
            if size > self.max_bytes:
                await self._reject(send)
                return
            body_messages.append(message)
            if not message.get("more_body", False):
                break

        async def replay_body():
            if body_messages:
                return body_messages.pop(0)
            return await receive()

        await self.app(scope, replay_body, send)

    @staticmethod
    async def _reject(send) -> None:
        body = b'{"detail":"Tre\xc5\x9b\xc4\x87 \xc5\xbc\xc4\x85dania jest za du\xc5\xbca."}'
        await send({
            "type": "http.response.start",
            "status": status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            "headers": [(b"content-type", b"application/json; charset=utf-8"), (b"content-length", str(len(body)).encode()), (b"connection", b"close")],
        })
        await send({"type": "http.response.body", "body": body})
