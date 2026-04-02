import asyncio
import time

from loguru import logger

from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject
from framework.starter_websocket.config.websocket_config_builder import WebSocketConfigBuilder
from framework.starter_websocket.constant.websocket_constants import WebSocketConstants
from framework.starter_websocket.message.json_websocket_message import JsonWebSocketMessage
from framework.starter_websocket.util.websocket_response_utils import WebSocketResponseUtils


@framework
class WebSocketHeartbeatManager:
    """WebSocket 心跳检测管理器"""

    response_utils: WebSocketResponseUtils = Inject()

    def __init__(self):
        self._last_activity: dict[str, float] = {}
        self._heartbeat_task: asyncio.Task | None = None
        self._running: bool = False

    def record_activity(self, client_id: str) -> None:
        """记录客户端活动（收到任何消息时调用）"""
        self._last_activity[client_id] = time.time()

    def remove_client(self, client_id: str) -> None:
        """移除客户端活动记录"""
        self._last_activity.pop(client_id, None)

    async def start(self, message_handler) -> None:
        """启动心跳检测任务"""
        if self._running:
            return

        self._running = True
        self._heartbeat_task = asyncio.create_task(self._heartbeat_loop(message_handler))
        logger.info(
            f"{WebSocketConstants.LOG_PREFIX_HEARTBEAT} "
            f"心跳检测已启动 (间隔: {WebSocketConfigBuilder.get_heartbeat_interval()}s, "
            f"超时: {WebSocketConfigBuilder.get_heartbeat_timeout()}s)"
        )

    async def stop(self) -> None:
        """停止心跳检测任务"""
        self._running = False
        if self._heartbeat_task:
            self._heartbeat_task.cancel()
            self._heartbeat_task = None
        self._last_activity.clear()
        logger.info(f"{WebSocketConstants.LOG_PREFIX_HEARTBEAT} 心跳检测已停止")

    async def _heartbeat_loop(self, message_handler) -> None:
        """心跳检测主循环"""
        try:
            while self._running:
                await asyncio.sleep(WebSocketConfigBuilder.get_heartbeat_interval())

                if not self._running:
                    break

                await self._check_and_ping(message_handler)

        except asyncio.CancelledError:
            logger.debug(f"{WebSocketConstants.LOG_PREFIX_HEARTBEAT} 心跳任务已取消")
        except Exception as e:
            logger.error(f"{WebSocketConstants.LOG_PREFIX_HEARTBEAT} 心跳检测异常: {e}")

    async def _check_and_ping(self, message_handler) -> None:
        """检查超时连接并发送 ping"""
        now = time.time()
        timeout = WebSocketConfigBuilder.get_heartbeat_timeout()

        session_manager = message_handler.session_manager
        all_sessions = session_manager.get_all_sessions()

        stale_client_ids = []
        ping_tasks = []

        for client_id, websocket in all_sessions.items():
            last_time = self._last_activity.get(client_id)

            if last_time is None:
                self._last_activity[client_id] = now
                continue

            elapsed = now - last_time
            if elapsed > timeout:
                stale_client_ids.append(client_id)
            else:
                ping_message = JsonWebSocketMessage.create_pong()
                ping_message.type = "ping"
                ping_tasks.append(self.response_utils.send_message(websocket, ping_message))

        if ping_tasks:
            await asyncio.gather(*ping_tasks, return_exceptions=True)

        for client_id in stale_client_ids:
            await self._disconnect_stale(client_id, message_handler)

    async def _disconnect_stale(self, client_id: str, message_handler) -> None:
        """断开超时客户端"""
        session_manager = message_handler.session_manager
        websocket = session_manager.get_session(client_id)

        if websocket is None:
            self.remove_client(client_id)
            return

        logger.warning(f"{WebSocketConstants.LOG_PREFIX_HEARTBEAT} 心跳超时, 断开客户端: {client_id}")

        try:
            await websocket.close(code=WebSocketConstants.GOING_AWAY_CLOSE_CODE)
        except (ConnectionError, RuntimeError):
            pass

        await message_handler.disconnect(websocket, client_id, WebSocketConstants.GOING_AWAY_CLOSE_CODE)
        self.remove_client(client_id)
