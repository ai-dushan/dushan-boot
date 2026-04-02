"""
配置异常
=======
Role: 关键配置缺失/不合法（log_level=ERROR）
Deps: BaseBusinessException / GlobalErrorCodeConstants
Called-by: ConfigBuilder / Starter 初始化
"""

from framework.common.exception.constants.global_error_code_constants import (
    GlobalErrorCodeConstants,
)
from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.exceptions.base_business_exception import (
    BaseBusinessException,
)


class ConfigurationException(BaseBusinessException):
    """配置异常：用于关键配置缺失/配置不合法等场景。"""

    log_level = "ERROR"

    def __init__(
        self,
        error_code: ErrorCode | None = None,
        msg: str | None = None,
        message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or GlobalErrorCodeConstants.ERROR_CONFIGURATION,
            msg=msg,
            message_key=message_key,
        )
