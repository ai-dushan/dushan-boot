from loguru import logger

from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject
from framework.starter_websocket.constant.websocket_constants import WebSocketConstants
from framework.starter_websocket.message.json_websocket_message import JsonWebSocketMessage
from framework.starter_websocket.util.websocket_response_utils import WebSocketResponseUtils


@framework
class ConsumerMessageDispatcher:
    """消费者消息分发器 — 根据 target_type 将消息路由到对应会话"""

    response_utils: WebSocketResponseUtils = Inject()

    async def dispatch(self, message_data: dict, message_handler) -> None:
        """根据 target_type 分发消息"""
        target_type = message_data.get("target_type")
        message_dict = message_data.get("message", {})
        message = JsonWebSocketMessage.from_dict(message_dict)

        session_manager = message_handler.session_manager

        if target_type == "client":
            client_id = message_data.get("target_id")
            websocket = session_manager.get_session(client_id)
            if websocket:
                await self.response_utils.send_message(websocket, message)

        elif target_type == "user":
            user_type = message_data.get("user_type")
            user_id = message_data.get("user_id")
            sessions = session_manager.get_user_sessions(user_type, user_id)
            for websocket in sessions:
                await self.response_utils.send_message(websocket, message)

        elif target_type == "tenant":
            tenant_id = message_data.get("tenant_id")
            sessions = session_manager.get_tenant_sessions(tenant_id)
            for websocket in sessions:
                await self.response_utils.send_message(websocket, message)

        elif target_type == "broadcast":
            exclude_ids = list(message_data.get("exclude_client_ids", []))
            await message_handler.broadcast_message(message, exclude_ids)

        else:
            logger.warning(
                f"{WebSocketConstants.LOG_PREFIX_CONSUMER} 未知的 target_type: {target_type}"
            )
