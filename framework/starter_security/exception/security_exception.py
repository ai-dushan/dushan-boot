from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.exceptions.server_exception import ServerException
from framework.starter_security.exception.security_error_codes import SecurityErrorCodes


class SecurityException(ServerException):
    """安全模块基础异常"""

    log_level = "ERROR"
    retryable = False

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or SecurityErrorCodes.AUTH_ERROR,
            msg=msg,
            message_key=message_key,
        )


class SecurityUserNotLoginException(SecurityException):
    """用户未登录异常"""

    log_level = "INFO"

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or SecurityErrorCodes.USER_NOT_LOGIN,
            msg=msg,
            message_key=message_key,
        )


class SecurityPermissionDeniedException(SecurityException):
    """权限不足异常"""

    log_level = "INFO"

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or SecurityErrorCodes.PERMISSION_DENIED,
            msg=msg,
            message_key=message_key,
        )


class SecurityRoleDeniedException(SecurityException):
    """角色不匹配异常"""

    log_level = "INFO"

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or SecurityErrorCodes.ROLE_DENIED,
            msg=msg,
            message_key=message_key,
        )


class SecurityScopeDeniedException(SecurityException):
    """范围不足异常"""

    log_level = "INFO"

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or SecurityErrorCodes.SCOPE_DENIED,
            msg=msg,
            message_key=message_key,
        )
