import asyncio

from loguru import logger

from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject
from framework.starter_websocket.constant.websocket_constants import WebSocketConstants
from framework.starter_websocket.message.json_websocket_message import JsonWebSocketMessage
from framework.starter_websocket.sender.abstract_websocket_message_sender import AbstractWebSocketMessageSender
from framework.starter_websocket.session.websocket_session_manager import WebSocketSessionManager
from framework.starter_websocket.util.websocket_response_utils import WebSocketResponseUtils


@framework
class LocalWebSocketMessageSender(AbstractWebSocketMessageSender):
    """本地 WebSocket 消息发送器（单实例模式）"""

    session_manager: WebSocketSessionManager = Inject()
    response_utils: WebSocketResponseUtils = Inject()

    async def send_to_client(self, client_id: str, message: JsonWebSocketMessage) -> bool:
        """发送消息到指定客户端"""
        websocket = self.session_manager.get_session(client_id)
        if websocket:
            result = await self.response_utils.send_message(websocket, message)
            if result:
                logger.debug(f"{WebSocketConstants.LOG_PREFIX_SENDER} 发送到客户端 {client_id} 成功")
            return result

        logger.warning(f"{WebSocketConstants.LOG_PREFIX_SENDER} 客户端 {client_id} 不存在")
        return False

    async def send_to_user(self, user_type: int, user_id: int, message: JsonWebSocketMessage) -> bool:
        """发送消息到指定用户的所有连接"""
        sessions = self.session_manager.get_user_sessions(user_type, user_id)
        if not sessions:
            logger.warning(f"{WebSocketConstants.LOG_PREFIX_SENDER} 用户 {user_type}:{user_id} 无活跃连接")
            return False

        tasks = [self.response_utils.send_message(ws, message) for ws in sessions]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        success_count = sum(1 for r in results if r is True)

        logger.debug(
            f"{WebSocketConstants.LOG_PREFIX_SENDER} "
            f"发送到用户 {user_type}:{user_id} 成功 {success_count}/{len(sessions)}"
        )
        return success_count > 0

    async def broadcast(self, message: JsonWebSocketMessage, exclude_client_ids: list[str] | None = None) -> int:
        """广播消息到所有连接（并发发送）"""
        exclude_ids = set(exclude_client_ids or [])
        sessions = self.session_manager.get_all_sessions()

        tasks = []
        for client_id, websocket in sessions.items():
            if client_id in exclude_ids:
                continue
            tasks.append(self.response_utils.send_message(websocket, message))

        if not tasks:
            return 0

        results = await asyncio.gather(*tasks, return_exceptions=True)
        success_count = sum(1 for r in results if r is True)

        logger.debug(f"{WebSocketConstants.LOG_PREFIX_SENDER} 广播成功 {success_count}/{len(tasks)}")
        return success_count

    async def send_to_tenant(self, tenant_id: int, message: JsonWebSocketMessage) -> int:
        """发送消息到指定租户的所有连接（并发发送）"""
        sessions = self.session_manager.get_tenant_sessions(tenant_id)
        if not sessions:
            logger.warning(f"{WebSocketConstants.LOG_PREFIX_SENDER} 租户 {tenant_id} 无活跃连接")
            return 0

        tasks = [self.response_utils.send_message(ws, message) for ws in sessions]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        success_count = sum(1 for r in results if r is True)

        logger.debug(
            f"{WebSocketConstants.LOG_PREFIX_SENDER} 发送到租户 {tenant_id} 成功 {success_count}/{len(sessions)}"
        )
        return success_count

