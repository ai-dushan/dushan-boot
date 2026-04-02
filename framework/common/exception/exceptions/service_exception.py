"""
服务异常
=======
Role: 业务逻辑异常，支持 ErrorCode.msg 占位符替换
Deps: BaseBusinessException / ErrorCode
Called-by: Service 层 / ExceptionThrower
"""

from typing import Any

from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.exceptions.base_business_exception import (
    BaseBusinessException,
)


class ServiceException(BaseBusinessException):
    """
    服务异常：用于业务逻辑异常场景。

    支持 ErrorCode.msg 中的 {} 占位符替换：
        raise ServiceException(ErrorCodeConstants.POST_NOT_ENABLE, post.name)
        raise ServiceException(ErrorCodeConstants.BATCH_MISMATCH, count1, count2)
        raise ServiceException(ErrorCodeConstants.DEPT_NOT_ENABLE, value=dept.name)
    """

    def __init__(
        self,
        error_code: ErrorCode,
        *args: Any,
        msg: str | None = None,
        message_key: str | None = None,
        value: Any = None,
    ):
        # 构建格式化参数列表：*args 优先，value= 作为兼容补充
        fmt_args = list(args)
        if value is not None and not fmt_args:
            fmt_args.append(value)

        super().__init__(
            error_code=error_code,
            msg=msg,
            message_key=message_key,
            format_args=fmt_args or None,
        )
