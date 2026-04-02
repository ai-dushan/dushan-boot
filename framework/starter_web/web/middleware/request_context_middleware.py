from starlette.requests import Request
from starlette.types import ASGIApp, Receive, Scope, Send

from framework.starter_web.web.context.request_context import RequestContext


class RequestContextMiddleware:
    """请求上下文中间件（Pure ASGI）"""

    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive, send)
        token = RequestContext.set(request)
        try:
            await self.app(scope, receive, send)
        finally:
            RequestContext.reset(token)
