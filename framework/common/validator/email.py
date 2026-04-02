"""
邮箱格式校验器
=============
Role: 校验邮箱格式（委托 ValidationUtils 正则），空值放行
Deps: ModelValidatorException / ValidationUtils
Called-by: 用户注册 / 通知配置相关 VO
"""
from typing import Any

from framework.common.exception.exceptions.model_validator_exception import ModelValidatorException
from framework.common.utils.validation.validation_utils import ValidationUtils


class Email:
    def __init__(self, field_name: str, error_msg: str):
        self.field_name = field_name
        self.error_msg = error_msg

    @classmethod
    def require_email(cls, field_name: str, value: Any, error_msg: str | None = None) -> str:
        if not isinstance(value, str):
            return value
        if value == "":
            return value

        if not ValidationUtils.validate_email(value):
            raise ModelValidatorException(
                msg=error_msg or f"{field_name} 格式不正确",
            )
        return value
