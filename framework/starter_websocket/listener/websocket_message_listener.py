from typing import Any, Protocol, runtime_checkable

from fastapi import WebSocket


@runtime_checkable
class WebSocketMessageListener(Protocol):
    """WebSocket 消息监听器协议接口"""

    async def on_connect(self, websocket: WebSocket, client_id: str) -> None:
        """连接建立时回调"""
        ...

    async def on_disconnect(self, websocket: WebSocket, client_id: str, close_code: int) -> None:
        """连接断开时回调"""
        ...

    async def on_message(self, websocket: WebSocket, client_id: str, message: dict[str, Any]) -> None:
        """收到消息时回调"""
        ...
