"""
字符串长度校验器
===============
Role: 校验字符串长度是否在 [min_length, max_length] 范围内
Deps: ModelValidatorException
Called-by: 用户名/密码/备注等有长度限制的 VO 字段
"""
from typing import Any

from framework.common.exception.exceptions.model_validator_exception import ModelValidatorException


class Length:
    def __init__(self, field_name: str, min_length: int, max_length: int, error_msg: str):
        self.field_name = field_name
        self.min_length = min_length
        self.max_length = max_length
        self.error_msg = error_msg

    @classmethod
    def require_length(
            cls, field_name: str, value: Any, min_length: int, max_length: int, error_msg: str | None = None
    ) -> Any:
        if not isinstance(value, str):
            return value

        length = len(value)
        if length < min_length or length > max_length:
            msg = error_msg or f"{field_name} 长度必须在 {min_length} 到 {max_length} 之间，当前长度：{length}"
            raise ModelValidatorException(
                msg=msg,
            )
        return value
