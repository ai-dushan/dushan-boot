from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.registry.error_code_decorator import error_code


@error_code
class SecurityErrorCodes:
    """
    安全模块错误码常量

    错误码段: 1_019_000 - 1_019_999
    """

    # 认证相关
    AUTH_ERROR = ErrorCode(1_019_000, msg="认证异常", message_key="security.auth_error")
    TOKEN_INVALID = ErrorCode(1_019_001, msg="无效的Token", message_key="security.token_invalid")
    TOKEN_EXPIRED = ErrorCode(1_019_002, msg="Token已过期", message_key="security.token_expired")
    USER_NOT_LOGIN = ErrorCode(1_019_003, msg="用户未登录", message_key="security.user_not_login")
    TOKEN_VERIFY_FAILED = ErrorCode(1_019_004, msg="Token验证失败", message_key="security.token_verify_failed")

    # 权限相关
    PERMISSION_DENIED = ErrorCode(1_019_011, msg="权限不足", message_key="security.permission_denied")
    ROLE_DENIED = ErrorCode(1_019_012, msg="角色不匹配", message_key="security.role_denied")
    SCOPE_DENIED = ErrorCode(1_019_013, msg="范围不足", message_key="security.scope_denied")
