import asyncio
from typing import Any

from fastapi import WebSocket
from loguru import logger

from framework.common.utils.date.date_utils import DateUtils
from framework.common.utils.id.id_utils import IdUtils
from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject
from framework.starter_websocket.constant.websocket_constants import WebSocketConstants
from framework.starter_websocket.context.websocket_request_context import WebSocketRequestContext
from framework.starter_websocket.enum.websocket_message_type import WebSocketMessageType
from framework.starter_websocket.exception.websocket_error_codes import WebSocketErrorCodes
from framework.starter_websocket.exception.websocket_exception import WebSocketException
from framework.starter_websocket.handler.websocket_message_router import WebSocketMessageRouter
from framework.starter_websocket.listener.websocket_message_listener import WebSocketMessageListener
from framework.starter_websocket.message.json_websocket_message import JsonWebSocketMessage
from framework.starter_websocket.session.websocket_session_manager import WebSocketSessionManager
from framework.starter_websocket.util.websocket_framework_utils import WebSocketFrameworkUtils
from framework.starter_websocket.util.websocket_response_utils import WebSocketResponseUtils


@framework
class WebSocketMessageHandler:
    """WebSocket 消息处理器"""

    session_manager: WebSocketSessionManager = Inject()
    message_router: WebSocketMessageRouter = Inject()
    response_utils: WebSocketResponseUtils = Inject()
    framework_utils: WebSocketFrameworkUtils = Inject()
    date_utils: DateUtils = Inject()
    id_utils: IdUtils = Inject()
    _request_context: WebSocketRequestContext = Inject()

    def __init__(self):
        self._listeners: list[WebSocketMessageListener] = []

    async def connect(self, websocket: WebSocket) -> str:
        """处理 WebSocket 连接"""
        client_id = self.id_utils.simple_uuid()
        self.framework_utils.set_client_id(websocket, client_id)

        login_user = self.framework_utils.get_login_user(websocket)
        user_id = getattr(login_user, "id", None) if login_user else None
        user_type = getattr(login_user, "user_type", 0) if login_user else 0
        tenant_id = self.framework_utils.get_tenant_id(websocket)

        self.session_manager.add_session(
            websocket=websocket, client_id=client_id, user_id=user_id, user_type=user_type, tenant_id=tenant_id
        )

        await self._notify_listeners_connect(websocket, client_id)

        await self.response_utils.send_success(
            websocket, WebSocketMessageType.CONNECT, payload={"client_id": client_id, "tenant_id": tenant_id}
        )

        logger.info(f"{WebSocketConstants.LOG_PREFIX_HANDLER} 连接建立: {client_id}")
        return client_id

    async def disconnect(self, websocket: WebSocket, client_id: str, close_code: int) -> None:
        """处理 WebSocket 断开连接"""
        self.session_manager.remove_session(client_id)
        await self._notify_listeners_disconnect(websocket, client_id, close_code)
        logger.info(f"{WebSocketConstants.LOG_PREFIX_HANDLER} 连接断开: {client_id}, code: {close_code}")

    async def process_message(self, websocket: WebSocket, client_id: str, message: dict[str, Any]) -> None:
        """处理收到的 WebSocket 消息"""
        await self._notify_listeners_message(websocket, client_id, message)
        await self._handle_message(websocket, client_id, message)

    async def _handle_message(self, websocket: WebSocket, client_id: str, message: dict[str, Any]) -> None:
        """路由并处理单条消息"""
        message_type = message.get("type", "")
        request_id = message.get("request_id")

        if message_type == WebSocketMessageType.PING:
            ping_payload = message.get("payload") or {}
            pong_payload = {
                "client_timestamp": ping_payload.get("client_timestamp", ""),
                "server_timestamp": self.date_utils.format_datetime_iso(self.date_utils.now()),
            }
            await self.response_utils.send_success(websocket, "pong", payload=pong_payload, request_id=request_id)
            return

        handler = self.message_router.get_handler(message_type)
        if handler:
            async with self._request_context.acquire(websocket, message_type, client_id):
                try:
                    await handler.handle(websocket, client_id, message)
                except WebSocketException as e:
                    logger.error(f"{WebSocketConstants.LOG_PREFIX_HANDLER} 处理器业务异常: {e.msg}")
                    await self.response_utils.send_error(websocket, e.error_code, request_id=request_id)
                except (ConnectionError, RuntimeError):
                    raise
                except Exception as e:
                    logger.error(f"{WebSocketConstants.LOG_PREFIX_HANDLER} 处理器执行异常: {e}")
                    await self.response_utils.send_error(
                        websocket, WebSocketErrorCodes.WEBSOCKET_ERROR, request_id=request_id
                    )
        else:
            logger.warning(f"{WebSocketConstants.LOG_PREFIX_HANDLER} 未找到消息类型 '{message_type}' 的处理器")
            await self.response_utils.send_error(
                websocket,
                WebSocketErrorCodes.MESSAGE_HANDLER_NOT_FOUND,
                payload={"type": message_type},
                request_id=request_id,
            )

    async def broadcast_message(
            self, message: JsonWebSocketMessage, exclude_client_ids: list[str] | None = None
    ) -> int:
        """广播消息到所有连接的客户端（并发发送）"""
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
        logger.debug(f"{WebSocketConstants.LOG_PREFIX_HANDLER} 广播完成, 成功: {success_count}/{len(tasks)}")
        return success_count

    async def send_to_client(self, client_id: str, message: JsonWebSocketMessage) -> bool:
        """发送消息到指定客户端"""
        websocket = self.session_manager.get_session(client_id)
        if websocket:
            return await self.response_utils.send_message(websocket, message)
        logger.warning(f"{WebSocketConstants.LOG_PREFIX_HANDLER} 客户端 {client_id} 不存在")
        return False

    def register_listener(self, listener: WebSocketMessageListener) -> None:
        """注册消息监听器"""
        self._listeners.append(listener)
        logger.debug(f"{WebSocketConstants.LOG_PREFIX_HANDLER} 注册监听器: {listener.__class__.__name__}")

    def get_active_connections(self) -> dict[str, WebSocket]:
        """获取活跃连接"""
        return self.session_manager.get_all_sessions()

    async def _notify_listeners_connect(self, websocket: WebSocket, client_id: str) -> None:
        for listener in self._listeners:
            try:
                await listener.on_connect(websocket, client_id)
            except Exception as e:
                logger.error(
                    f"{WebSocketConstants.LOG_PREFIX_HANDLER} 监听器 {listener.__class__.__name__}.on_connect 异常: {e}"
                )

    async def _notify_listeners_disconnect(self, websocket: WebSocket, client_id: str, close_code: int) -> None:
        for listener in self._listeners:
            try:
                await listener.on_disconnect(websocket, client_id, close_code)
            except Exception as e:
                logger.error(
                    f"{WebSocketConstants.LOG_PREFIX_HANDLER} "
                    f"监听器 {listener.__class__.__name__}.on_disconnect 异常: {e}"
                )

    async def _notify_listeners_message(self, websocket: WebSocket, client_id: str, message: dict[str, Any]) -> None:
        for listener in self._listeners:
            try:
                await listener.on_message(websocket, client_id, message)
            except Exception as e:
                logger.error(
                    f"{WebSocketConstants.LOG_PREFIX_HANDLER} 监听器 {listener.__class__.__name__}.on_message 异常: {e}"
                )

    def _format_log_message(self, data: dict[str, Any] | str) -> str:
        """格式化消息用于日志记录"""
        text = data if isinstance(data, str) else str(data)
        return text[:200] + "..." if len(text) > 200 else text
