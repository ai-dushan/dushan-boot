"""
非空白校验器
===========
Role: 校验字段不为 None 且非纯空白字符串（str.strip() 后非空）
Deps: ModelValidatorException
Called-by: 名称/标题等必填文本 VO 字段
"""
from typing import Any

from framework.common.exception.exceptions.model_validator_exception import ModelValidatorException


class NotBlank:
    @classmethod
    def require_not_blank(cls, field_name: str, value: Any, error_msg: str | None = None) -> Any:
        final_error_msg = error_msg or f"字段 '{field_name}' 不能为空白"

        if value is None:
            raise ModelValidatorException(
                msg=final_error_msg,
            )

        if isinstance(value, str):
            if not value.strip():
                raise ModelValidatorException(
                    msg=final_error_msg,
                )

        return value
