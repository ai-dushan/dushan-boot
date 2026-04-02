from typing import Final


class WebSocketConstants:
    """WebSocket 模块常量类"""

    # 日志前缀
    LOG_PREFIX_STARTER: Final[str] = "【WebSocketStarter】"
    LOG_PREFIX_HANDLER: Final[str] = "【WebSocketHandler】"
    LOG_PREFIX_ROUTER: Final[str] = "【WebSocketRouter】"
    LOG_PREFIX_SESSION: Final[str] = "【WebSocketSession】"
    LOG_PREFIX_GROUP: Final[str] = "【WebSocketGroup】"
    LOG_PREFIX_SENDER: Final[str] = "【WebSocketSender】"
    LOG_PREFIX_CONSUMER: Final[str] = "【WebSocketConsumer】"
    LOG_PREFIX_SECURITY: Final[str] = "【WebSocketSecurity】"
    LOG_PREFIX_HEARTBEAT: Final[str] = "【WebSocketHeartbeat】"
    LOG_PREFIX_LIMITER: Final[str] = "【WebSocketLimiter】"

    # 关闭码
    DEFAULT_CLOSE_CODE: Final[int] = 1000
    GOING_AWAY_CLOSE_CODE: Final[int] = 1001
    SERVER_ERROR_CLOSE_CODE: Final[int] = 1011

    CONNECTION_LIMIT_CLOSE_CODE: Final[int] = 4003

    # 属性键
    ATTRIBUTE_CLIENT_ID: Final[str] = "client_id"
