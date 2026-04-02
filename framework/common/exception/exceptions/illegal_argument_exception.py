"""
参数非法异常
===========
Role: 业务层主动校验请求参数不合法（log_level=INFO）
Deps: BaseBusinessException / GlobalErrorCodeConstants
Called-by: Service 层参数校验
"""

from framework.common.exception.constants.global_error_code_constants import (
    GlobalErrorCodeConstants,
)
from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.exceptions.base_business_exception import (
    BaseBusinessException,
)


class IllegalArgumentException(BaseBusinessException):
    """参数异常：用于业务层主动校验请求参数不合法的场景。"""

    log_level = "INFO"

    def __init__(
        self,
        error_code: ErrorCode | None = None,
        msg: str | None = None,
        message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or GlobalErrorCodeConstants.BAD_REQUEST,
            msg=msg,
            message_key=message_key,
        )
