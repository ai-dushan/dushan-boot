from loguru import logger

from framework.starter_di.decorators.components import framework
from framework.starter_di.starter.di_bootstrap import get_bean
from framework.starter_websocket.config.websocket_config_builder import WebSocketConfigBuilder
from framework.starter_websocket.constant.websocket_constants import WebSocketConstants
from framework.starter_websocket.sender.abstract_websocket_message_sender import AbstractWebSocketMessageSender


@framework
class WebSocketMessageSenderFactory:
    """WebSocket 消息发送器工厂（延迟加载）"""

    def __init__(self):
        self._sender: AbstractWebSocketMessageSender | None = None

    def get_sender(self) -> AbstractWebSocketMessageSender:
        """获取消息发送器（按需加载对应实现）"""
        if self._sender is not None:
            return self._sender

        sender_type = WebSocketConfigBuilder.get_sender_type()

        if sender_type == "redis":
            from framework.starter_websocket.sender.redis_websocket_message_sender import RedisWebSocketMessageSender

            self._sender = get_bean(bean_type=RedisWebSocketMessageSender)
            logger.info(f"{WebSocketConstants.LOG_PREFIX_SENDER} 使用 Redis 消息发送器")

        elif sender_type == "rabbitmq":
            from framework.starter_websocket.sender.rabbitmq_websocket_message_sender import (
                RabbitMQWebSocketMessageSender,
            )

            self._sender = get_bean(bean_type=RabbitMQWebSocketMessageSender)
            logger.info(f"{WebSocketConstants.LOG_PREFIX_SENDER} 使用 RabbitMQ 消息发送器")

        else:
            from framework.starter_websocket.sender.local_websocket_message_sender import LocalWebSocketMessageSender

            self._sender = get_bean(bean_type=LocalWebSocketMessageSender)
            logger.info(f"{WebSocketConstants.LOG_PREFIX_SENDER} 使用 Local 消息发送器")

        return self._sender
