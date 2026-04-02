"""
非空校验器
=========
Role: 校验字段值不为 None（最基础的必填校验）
Deps: ModelValidatorException
Called-by: 所有必填 VO 字段
"""
from typing import Any

from framework.common.exception.exceptions.model_validator_exception import ModelValidatorException


class NotNull:
    @classmethod
    def require_not_null(cls, field_name: str, value: Any, error_msg: str | None = None) -> Any:
        if value is None:
            msg = error_msg or f"字段 '{field_name}' 不能为空 (null)"
            raise ModelValidatorException(
                msg=msg,
            )
        return value
