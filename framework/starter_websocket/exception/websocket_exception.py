from typing import Any

from framework.common.exception.exceptions.base_business_exception import BaseBusinessException, ErrorCode
from framework.starter_websocket.exception.websocket_error_codes import WebSocketErrorCodes


class WebSocketException(BaseBusinessException):
    """WebSocket 模块异常"""

    def __init__(self, error_code: ErrorCode = None, msg: str | None = None, payload: dict[str, Any] | None = None):
        if error_code is None:
            error_code = WebSocketErrorCodes.WEBSOCKET_ERROR
        super().__init__(error_code=error_code, msg=msg)
        self.payload = payload or {}


class WebSocketAuthenticationException(WebSocketException):
    """WebSocket 认证异常"""

    def __init__(self, msg: str | None = None, payload: dict[str, Any] | None = None):
        super().__init__(error_code=WebSocketErrorCodes.AUTHENTICATION_ERROR, msg=msg, payload=payload)


class WebSocketConnectionException(WebSocketException):
    """WebSocket 连接异常"""

    def __init__(self, msg: str | None = None, payload: dict[str, Any] | None = None):
        super().__init__(error_code=WebSocketErrorCodes.CONNECTION_ERROR, msg=msg, payload=payload)


class WebSocketMessageException(WebSocketException):
    """WebSocket 消息异常"""

    def __init__(self, msg: str | None = None, payload: dict[str, Any] | None = None):
        super().__init__(error_code=WebSocketErrorCodes.MESSAGE_FORMAT_ERROR, msg=msg, payload=payload)


class WebSocketConnectionLimitException(WebSocketException):
    """WebSocket 连接数超限异常"""

    def __init__(self, msg: str | None = None, payload: dict[str, Any] | None = None):
        super().__init__(error_code=WebSocketErrorCodes.CONNECTION_LIMIT_EXCEEDED, msg=msg, payload=payload)
