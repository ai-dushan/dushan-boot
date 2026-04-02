"""
WebSocket 握手拦截器 — 验证来源合法性。

职责：Origin 合法性校验
依赖：WebSocketConfigBuilder / WebSocketFrameworkUtils
被调用：WebSocket 连接建立时
"""

from fastapi import WebSocket
from loguru import logger

from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject
from framework.starter_websocket.config.websocket_config_builder import WebSocketConfigBuilder
from framework.starter_websocket.constant.websocket_constants import WebSocketConstants
from framework.starter_websocket.exception.websocket_error_codes import WebSocketErrorCodes
from framework.starter_websocket.exception.websocket_exception import WebSocketException
from framework.starter_websocket.util.websocket_framework_utils import WebSocketFrameworkUtils


@framework
class WebSocketHandshakeInterceptor:
    """WebSocket 握手拦截器"""

    framework_utils: WebSocketFrameworkUtils = Inject()

    async def intercept_handshake(self, websocket: WebSocket) -> None:
        """拦截 WebSocket 握手，检查来源"""
        await self._check_origin(websocket)

    async def _check_origin(self, websocket: WebSocket) -> None:
        """检查请求来源"""
        allowed_origins = WebSocketConfigBuilder.get_allowed_origins()
        if not allowed_origins or "*" in allowed_origins:
            return

        origin = websocket.headers.get("origin")
        if not origin or origin not in allowed_origins:
            logger.warning(f"{WebSocketConstants.LOG_PREFIX_SECURITY} 来源不被允许: {origin}")
            raise WebSocketException(
                WebSocketErrorCodes.ORIGIN_NOT_ALLOWED, msg="来源不被允许", payload={"origin": origin}
            )
