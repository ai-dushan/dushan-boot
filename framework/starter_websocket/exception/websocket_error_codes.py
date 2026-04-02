from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.registry.error_code_decorator import error_code


@error_code
class WebSocketErrorCodes:
    """WebSocket 错误码常量 (1010001 - 1010099)"""

    # 1010000: 基类默认错误码
    WEBSOCKET_ERROR = ErrorCode(1010000, "WebSocket 模块异常")

    # 1010001-1010010: 连接相关
    CONNECTION_ERROR = ErrorCode(1010001, "WebSocket 连接错误")
    CONNECTION_CLOSED = ErrorCode(1010002, "WebSocket 连接已关闭")
    CONNECTION_LIMIT_EXCEEDED = ErrorCode(1010003, "连接数超出限制")

    # 1010011-1010020: 认证相关
    AUTHENTICATION_ERROR = ErrorCode(1010011, "认证失败")
    TOKEN_INVALID = ErrorCode(1010012, "令牌无效或已过期")
    TOKEN_MISSING = ErrorCode(1010013, "缺少认证令牌")

    # 1010021-1010030: 消息相关
    MESSAGE_FORMAT_ERROR = ErrorCode(1010021, "消息格式错误")
    MESSAGE_TYPE_UNKNOWN = ErrorCode(1010022, "未知的消息类型")
    MESSAGE_HANDLER_NOT_FOUND = ErrorCode(1010023, "消息处理器未找到")
    MESSAGE_SEND_FAILED = ErrorCode(1010024, "消息发送失败")

    # 1010031-1010040: 会话相关
    SESSION_NOT_FOUND = ErrorCode(1010031, "会话不存在")
    SESSION_EXPIRED = ErrorCode(1010032, "会话已过期")
    HEARTBEAT_TIMEOUT = ErrorCode(1010033, "心跳超时")

    # 1010041-1010050: 安全相关
    POLICY_VIOLATION = ErrorCode(1010041, "策略违规")
    ORIGIN_NOT_ALLOWED = ErrorCode(1010042, "来源不被允许")

    # 1010051-1010060: 消费者/发送器相关
    CONSUMER_ERROR = ErrorCode(1010051, "消息消费者异常")
    SENDER_ERROR = ErrorCode(1010052, "消息发送器异常")
