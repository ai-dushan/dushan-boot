from typing import Any

from fastapi import WebSocket
from loguru import logger

from framework.common.exception.core.error_code import ErrorCode
from framework.starter_di.decorators.components import util
from framework.starter_websocket.constant.websocket_constants import WebSocketConstants
from framework.starter_websocket.message.json_websocket_message import JsonWebSocketMessage
from framework.starter_websocket.response.websocket_response import WebSocketResponse


@util
class WebSocketResponseUtils:
    """WebSocket 响应工具类"""

    async def send_json(self, websocket: WebSocket, data: dict[str, Any]) -> bool:
        """发送 JSON 数据"""
        try:
            await websocket.send_json(data)
            return True
        except (ConnectionError, RuntimeError) as e:
            logger.warning(f"{WebSocketConstants.LOG_PREFIX_SENDER} send_json 失败(连接已关闭): {e}")
            return False

    async def send_message(self, websocket: WebSocket, message: JsonWebSocketMessage) -> bool:
        """发送 WebSocket 消息"""
        try:
            await websocket.send_text(message.to_json())
            return True
        except (ConnectionError, RuntimeError) as e:
            logger.warning(f"{WebSocketConstants.LOG_PREFIX_SENDER} send_message 失败(连接已关闭): {e}")
            return False

    async def send_success(
            self, websocket: WebSocket, type: str, payload: dict[str, Any] = None, request_id: str | None = None
    ) -> bool:
        """发送成功响应"""
        response = WebSocketResponse.success_response(type=type, payload=payload, request_id=request_id)
        return await self.send_json(websocket, response.to_dict())

    async def send_error(
            self, websocket: WebSocket, error_code: ErrorCode, payload: dict[str, Any] = None,
            request_id: str | None = None
    ) -> bool:
        """发送错误响应"""
        response = WebSocketResponse.from_error_code(error_code=error_code, payload=payload)
        if request_id:
            response.request_id = request_id
        return await self.send_json(websocket, response.to_dict())

    async def send_pong(self, websocket: WebSocket, request_id: str | None = None) -> bool:
        """发送 PONG 响应"""
        message = JsonWebSocketMessage.create_pong(request_id)
        return await self.send_message(websocket, message)
