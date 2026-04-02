from typing import Protocol, runtime_checkable


@runtime_checkable
class AbstractWebSocketMessageConsumer(Protocol):
    """WebSocket 消息消费者协议接口"""

    def start_consumer(self) -> None:
        """启动消费者"""
        ...

    def stop_consumer(self) -> None:
        """停止消费者"""
        ...

    async def handle_message(self, message_data: dict) -> None:
        """处理接收到的消息"""
        ...
