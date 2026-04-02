"""
正则模式校验器
=============
Role: 校验字符串是否匹配自定义正则表达式（re.match）
Deps: ModelValidatorException
Called-by: 编码/格式有特殊规则的 VO 字段
"""
import re
from typing import Any

from framework.common.exception.exceptions.model_validator_exception import ModelValidatorException


class Pattern:
    def __init__(self, field_name: str, pattern: str, error_msg: str):
        self.field_name = field_name
        self.pattern = pattern
        self.error_msg = error_msg

    @classmethod
    def require_pattern(cls, field_name: str, value: Any, pattern: str, error_msg: str | None = None) -> Any:
        if not isinstance(value, str):
            return value
        if not re.match(pattern, value):
            msg = error_msg or f"{field_name} 不符合模式 {pattern}"
            raise ModelValidatorException(
                msg=msg,
            )
        return value
