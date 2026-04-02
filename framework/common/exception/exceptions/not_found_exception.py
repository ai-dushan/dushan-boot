"""
资源不存在异常
=============
Role: 查询不到目标资源（默认 404）
Deps: BaseBusinessException / GlobalErrorCodeConstants
Called-by: Service 层 getById 校验
"""

from framework.common.exception.constants.global_error_code_constants import (
    GlobalErrorCodeConstants,
)
from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.exceptions.base_business_exception import (
    BaseBusinessException,
)


class NotFoundException(BaseBusinessException):
    """资源不存在异常：用于查询不到资源等场景。"""

    def __init__(
        self,
        error_code: ErrorCode | None = None,
        msg: str | None = None,
        message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or GlobalErrorCodeConstants.NOT_FOUND,
            msg=msg,
            message_key=message_key,
        )
