"""
全局错误码常量
=============
Role: 定义系统保留的错误码（HTTP 映射 + 自定义段）
Deps: ErrorCode / @error_code 装饰器
Called-by: 全局异常处理器 / Controller / Service
"""

from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.registry.error_code_decorator import error_code


@error_code
class GlobalErrorCodeConstants:
    """
    全局错误码常量

    约束：
    - 0：成功
    - 1~999：系统保留段（含 HTTP 类错误码映射）
    """

    SUCCESS = ErrorCode(0, msg="成功")
    UNKNOWN_ERROR = ErrorCode(-1, msg="未知错误，请联系管理员")

    # ========== 客户端错误段 ==========
    BAD_REQUEST = ErrorCode(
        400, msg="请求参数不正确", message_key="exception.bad_request"
    )
    UNAUTHORIZED = ErrorCode(
        401, msg="账号未登录", message_key="exception.unauthorized"
    )
    FORBIDDEN = ErrorCode(403, msg="没有该操作权限", message_key="exception.forbidden")
    NOT_FOUND = ErrorCode(404, msg="请求未找到", message_key="exception.not_found")
    METHOD_NOT_ALLOWED = ErrorCode(
        405, msg="请求方法不正确", message_key="exception.method_not_allowed"
    )
    CONFLICT = ErrorCode(
        409, msg="请求冲突/资源状态冲突", message_key="exception.conflict"
    )
    LOCKED = ErrorCode(423, msg="请求失败，请稍后重试", message_key="exception.locked")
    TOO_MANY_REQUESTS = ErrorCode(
        429, msg="请求过于频繁，请稍后重试", message_key="exception.too_many_requests"
    )
    VALIDATION_ERROR = ErrorCode(
        422, msg="请求参数不正确", message_key="exception.validation_error"
    )

    # ========== 服务端错误段 ==========
    INTERNAL_SERVER_ERROR = ErrorCode(
        500, msg="系统异常", message_key="exception.internal_server_error"
    )
    NOT_IMPLEMENTED = ErrorCode(
        501, msg="功能未实现/未开启", message_key="exception.not_implemented"
    )
    ERROR_CONFIGURATION = ErrorCode(
        502, msg="错误的配置项", message_key="exception.error_configuration"
    )
    SERVICE_UNAVAILABLE = ErrorCode(
        503, msg="服务暂时不可用", message_key="exception.service_unavailable"
    )

    # ========== 自定义错误段 ==========
    REPEATED_REQUESTS = ErrorCode(
        900, msg="重复请求，请稍后重试", message_key="exception.repeated_requests"
    )
    DEMO_DENY = ErrorCode(
        901, msg="演示模式，禁止写操作", message_key="exception.demo_deny"
    )
    SIGNATURE_MISMATCH = ErrorCode(
        902, msg="签名不匹配", message_key="exception.signature_mismatch"
    )
    UNKNOWN = ErrorCode(999, msg="未知错误", message_key="exception.unknown")
