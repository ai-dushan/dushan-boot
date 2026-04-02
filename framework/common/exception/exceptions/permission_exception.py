"""
权限异常
=======
Role: 用户无权执行目标操作（log_level=INFO, 默认 403）
Deps: BaseBusinessException / GlobalErrorCodeConstants
Called-by: starter_security 权限校验
"""

from framework.common.exception.constants.global_error_code_constants import (
    GlobalErrorCodeConstants,
)
from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.exceptions.base_business_exception import (
    BaseBusinessException,
)


class PermissionException(BaseBusinessException):
    """权限异常：用于用户无权执行目标操作的场景。"""

    log_level = "INFO"

    def __init__(
        self,
        error_code: ErrorCode | None = None,
        msg: str | None = None,
        message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or GlobalErrorCodeConstants.FORBIDDEN,
            msg=msg,
            message_key=message_key,
        )
