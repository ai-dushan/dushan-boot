from loguru import logger
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from framework.starter_web.web.context.request_body_context import RequestBodyContext


class RequestBodyCacheMiddleware:
    """请求体缓存中间件（Pure ASGI）

    核心改进：通过包装 receive 函数实现 body 缓存和重放，
    避免 BaseHTTPMiddleware 的 body 流竞态条件。
    """

    CACHEABLE_CONTENT_TYPES = {
        b"application/json",
        b"application/x-www-form-urlencoded",
    }

    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        if not self._should_cache_body(scope):
            await self.app(scope, receive, send)
            return

        # 收集完整的 body
        body_chunks: list[bytes] = []
        body_received = False

        async def cached_receive() -> Message:
            nonlocal body_received

            if body_received:
                # body 已经被读过了，返回缓存的数据
                return {
                    "type": "http.request",
                    "body": b"".join(body_chunks),
                    "more_body": False,
                }

            # 首次读取：从原始 receive 收集所有 body chunks
            while True:
                message = await receive()
                if message["type"] == "http.request":
                    chunk = message.get("body", b"")
                    if chunk:
                        body_chunks.append(chunk)
                    if not message.get("more_body", False):
                        body_received = True
                        return {
                            "type": "http.request",
                            "body": b"".join(body_chunks),
                            "more_body": False,
                        }
                elif message["type"] == "http.disconnect":
                    return message

        # 将 body 设置到上下文
        token = None
        try:
            # 预读 body 并缓存
            first_msg = await cached_receive()
            cached_body = first_msg.get("body", b"")
            token = RequestBodyContext.set(cached_body)

            # 创建一个已经读完的 receive 包装器
            async def replay_receive() -> Message:
                return {
                    "type": "http.request",
                    "body": cached_body,
                    "more_body": False,
                }

            await self.app(scope, replay_receive, send)
        except Exception as e:
            logger.error(f"【RequestBodyCacheMiddleware】处理请求失败: {e}")
            raise
        finally:
            if token is not None:
                RequestBodyContext.reset(token)

    @staticmethod
    def _should_cache_body(scope: Scope) -> bool:
        """判断是否应该缓存请求体"""
        headers = dict(scope.get("headers", []))
        content_type = headers.get(b"content-type", b"").lower()
        return any(ct in content_type for ct in RequestBodyCacheMiddleware.CACHEABLE_CONTENT_TYPES)
