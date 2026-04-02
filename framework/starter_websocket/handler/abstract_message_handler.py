from typing import Any, Protocol, runtime_checkable

from fastapi import WebSocket


@runtime_checkable
class AbstractMessageHandler(Protocol):
    """消息处理器协议接口"""

    def get_type(self) -> str:
        """返回此处理器处理的消息类型"""
        ...

    async def handle(self, websocket: WebSocket, client_id: str, message: dict[str, Any]) -> None:
        """处理消息"""
        ...
