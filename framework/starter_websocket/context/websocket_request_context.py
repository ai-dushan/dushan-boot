"""
WebSocket 请求上下文管理器 — 为每条消息建立请求上下文。

职责：客户端 IP 注入
依赖：WebSocketFrameworkUtils
被调用：WebSocket 消息处理时
"""

import contextvars
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import WebSocket

from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject
from framework.starter_websocket.util.websocket_framework_utils import WebSocketFrameworkUtils

# 客户端 IP 上下文变量
_client_ip_var: contextvars.ContextVar[str] = contextvars.ContextVar("client_ip", default="")


@framework
class WebSocketRequestContext:
    """WebSocket 请求上下文管理器

    为每条 WebSocket 业务消息建立请求上下文：
    1. 客户端 IP（ContextVar 注入）
    """

    _framework_utils: WebSocketFrameworkUtils = Inject()

    @asynccontextmanager
    async def acquire(self, websocket: WebSocket, message_type: str, client_id: str) -> AsyncIterator[None]:
        """获取 WebSocket 请求上下文（async with 使用）"""
        ip_token = self._inject_client_ip(websocket)
        try:
            yield
        finally:
            if ip_token is not None:
                _client_ip_var.reset(ip_token)

    @staticmethod
    def get_client_ip() -> str:
        """获取当前上下文的客户端 IP"""
        return _client_ip_var.get()

    # -------------------- 私有方法 --------------------

    @staticmethod
    def _inject_client_ip(websocket: WebSocket) -> contextvars.Token | None:
        """注入客户端 IP"""
        if websocket.client:
            return _client_ip_var.set(websocket.client.host)
        return None
