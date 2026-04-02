"""
事件模块错误码常量。

错误码段: 1_016_000 - 1_016_999
"""

from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.registry.error_code_decorator import error_code


@error_code
class EventErrorCodeConstants:
    """事件模块错误码常量"""

    EVENT_ERROR = ErrorCode(1_016_000, msg="事件模块异常", message_key="event.error")

    # 发布相关
    EVENT_PUBLISH_FAILED = ErrorCode(1_016_001, msg="事件发布失败", message_key="event.publish_failed")
    EVENT_HANDLER_EXECUTION_FAILED = ErrorCode(
        1_016_002, msg="事件处理器执行失败", message_key="event.handler_execution_failed"
    )

    # 订阅相关
    EVENT_SUBSCRIBE_FAILED = ErrorCode(1_016_011, msg="事件订阅失败", message_key="event.subscribe_failed")
    EVENT_INVALID_HANDLER = ErrorCode(1_016_012, msg="无效的事件处理器", message_key="event.invalid_handler")

    # 初始化相关
    EVENT_INIT_FAILED = ErrorCode(1_016_021, msg="事件系统初始化失败", message_key="event.init_failed")
    EVENT_HANDLER_REGISTER_FAILED = ErrorCode(
        1_016_022, msg="事件处理器注册失败", message_key="event.handler_register_failed"
    )
