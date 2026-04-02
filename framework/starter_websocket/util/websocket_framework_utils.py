"""
WebSocket 框架工具类 — WebSocket 连接状态管理。

职责：客户端 ID 的读写
依赖：WebSocketConstants
被调用：WebSocketStarter / WebSocketHandshakeInterceptor
"""

from typing import Any

from fastapi import WebSocket

from framework.starter_di.decorators.components import util
from framework.starter_websocket.constant.websocket_constants import WebSocketConstants


@util
class WebSocketFrameworkUtils:
    """WebSocket 框架工具类"""

    def _get_state(self, websocket: WebSocket) -> dict[str, Any]:
        """获取 WebSocket 的 state 字典"""
        if not hasattr(websocket.state, "_websocket_attrs"):
            websocket.state._websocket_attrs = {}
        return websocket.state._websocket_attrs

    def get_client_id(self, websocket: WebSocket) -> str | None:
        """获取客户端ID"""
        state = self._get_state(websocket)
        return state.get(WebSocketConstants.ATTRIBUTE_CLIENT_ID)

    def set_client_id(self, websocket: WebSocket, client_id: str) -> None:
        """设置客户端ID"""
        state = self._get_state(websocket)
        state[WebSocketConstants.ATTRIBUTE_CLIENT_ID] = client_id
