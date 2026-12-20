"""Browser boundary for the single-household loopback application."""
from __future__ import annotations

import secrets

from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import PlainTextResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send


class LocalAccess:
    def __init__(self, app: ASGIApp, protected: bool) -> None:
        self.app = app
        self.key = secrets.token_urlsafe(32)
        self.protected = protected

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] not in ("http", "websocket"):
            await self.app(scope, receive, send)
            return
        headers = Headers(scope=scope)
        host = headers.get("host", "")
        allowed = {"localhost", "127.0.0.1"}
        if not self.protected:
            allowed.add("testserver")
        origin = headers.get("origin")
        page = scope["path"] in ("/", "/index.html")
        cookie = f"miraaz={self.key}"
        probe = scope["path"] == "/readyz" and scope.get("method") == "GET"
        denied = (
            host.split(":")[0] not in allowed
            or (origin is not None and origin != f"http://{host}")
            or (self.protected and not page and not probe
                and cookie not in headers.get("cookie", "").split("; "))
        )
        if denied:
            if scope["type"] == "websocket":
                await send({"type": "websocket.close", "code": 1008})
            else:
                await PlainTextResponse("Open Miraaz locally", 403)(scope, receive, send)
            return

        async def respond(message: Message) -> None:
            if message["type"] == "http.response.start":
                response = MutableHeaders(scope=message)
                response["Cache-Control"] = "no-store"
                response["X-Frame-Options"] = "DENY"
                response["Referrer-Policy"] = "no-referrer"
                if page and self.protected:
                    response["Set-Cookie"] = cookie + "; HttpOnly; SameSite=Strict; Path=/"
            await send(message)

        await self.app(scope, receive, respond)
