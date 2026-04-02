"""
服务端异常
=========
Role: 系统异常（log_level=ERROR, retryable=True）
Deps: BaseBusinessException / GlobalErrorCodeConstants
Called-by: 全局异常处理器 兜底
"""

from framework.common.exception.constants.global_error_code_constants import (
    GlobalErrorCodeConstants,
)
from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.exceptions.base_business_exception import (
    BaseBusinessException,
)


class ServerException(BaseBusinessException):
    """服务端异常：用于系统异常场景。"""

    log_level = "ERROR"
    retryable = True

    def __init__(
        self,
        error_code: ErrorCode | None = None,
        msg: str | None = None,
        message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or GlobalErrorCodeConstants.INTERNAL_SERVER_ERROR,
            msg=msg,
            message_key=message_key,
        )
