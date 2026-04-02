"""
认证异常
=======
Role: Token 无效/过期/未登录场景（log_level=INFO）
Deps: BaseBusinessException / GlobalErrorCodeConstants
Called-by: starter_security 认证流程
"""

from framework.common.exception.constants.global_error_code_constants import (
    GlobalErrorCodeConstants,
)
from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.exceptions.base_business_exception import (
    BaseBusinessException,
)


class AuthException(BaseBusinessException):
    """认证异常：用于 Token 无效/过期/未登录等场景。"""

    log_level = "INFO"

    def __init__(
        self,
        error_code: ErrorCode | None = None,
        msg: str | None = None,
        message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or GlobalErrorCodeConstants.UNAUTHORIZED,
            msg=msg,
            message_key=message_key,
        )
