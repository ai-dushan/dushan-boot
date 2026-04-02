from typing import Protocol, runtime_checkable

from framework.starter_websocket.message.json_websocket_message import JsonWebSocketMessage


@runtime_checkable
class AbstractWebSocketMessageSender(Protocol):
    """WebSocket 消息发送器协议接口"""

    async def send_to_client(self, client_id: str, message: JsonWebSocketMessage) -> bool:
        """发送消息到指定客户端"""
        ...

    async def send_to_user(self, user_type: int, user_id: int, message: JsonWebSocketMessage) -> bool:
        """发送消息到指定用户的所有连接"""
        ...

    async def broadcast(self, message: JsonWebSocketMessage, exclude_client_ids: list[str] | None = None) -> int:
        """广播消息到所有连接"""
        ...

    async def send_to_tenant(self, tenant_id: int, message: JsonWebSocketMessage) -> int:
        """发送消息到指定租户的所有连接"""
        ...
