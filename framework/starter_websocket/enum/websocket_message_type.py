from enum import Enum


class WebSocketMessageType(str, Enum):
    """WebSocket 消息类型枚举"""

    PING = "ping"
    PONG = "pong"
    MESSAGE = "message"
    BROADCAST = "broadcast"
    ERROR = "error"
    CONNECT = "connect"
    DISCONNECT = "disconnect"
    SUBSCRIBE = "subscribe"
    UNSUBSCRIBE = "unsubscribe"
    GROUP_MESSAGE = "group_message"
