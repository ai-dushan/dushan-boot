"""
模型验证异常
===========
Role: Pydantic 模型验证失败（log_level=INFO）
Deps: BaseBusinessException / GlobalErrorCodeConstants
Called-by: VO / DTO model_validator
"""

from framework.common.exception.constants.global_error_code_constants import (
    GlobalErrorCodeConstants,
)
from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.exceptions.base_business_exception import (
    BaseBusinessException,
)


class ModelValidatorException(BaseBusinessException):
    """模型验证异常：用于 Pydantic 模型验证失败场景。"""

    log_level = "INFO"

    def __init__(
        self,
        error_code: ErrorCode | None = None,
        msg: str | None = None,
        message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or GlobalErrorCodeConstants.VALIDATION_ERROR,
            msg=msg,
            message_key=message_key,
        )
