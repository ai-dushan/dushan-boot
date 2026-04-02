"""
最小值校验器
===========
Role: 校验数值 ≥ 指定最小值（自动类型对齐后比较）
Deps: ModelValidatorException
Called-by: 数量/金额等 VO 字段下限校验
"""
from typing import Any

from framework.common.exception.exceptions.model_validator_exception import ModelValidatorException


class Min:
    def __init__(self, field_name: str, min_value: Any, error_msg: str = "值必须大于等于指定的最小值"):
        self.field_name = field_name
        self.min_value = min_value
        self.error_msg = error_msg

    @classmethod
    def require_min(cls, field_name: str, value: Any, min_value: Any, error_msg: str | None = None) -> Any:
        if value is None:
            return None

        # 尝试将值转换为与最小值相同的类型，以便进行比较
        try:
            converted_value = type(min_value)(value) if not isinstance(value, type(min_value)) else value
        except (ValueError, TypeError):
            raise ModelValidatorException(msg=f"字段 '{field_name}' 的值 '{value}' 无法转换为可比较的类型")

        # 执行最小值校验
        if converted_value < min_value:
            msg = error_msg or f"字段 '{field_name}' 的值 '{value}' 必须大于或等于 {min_value}"
            raise ModelValidatorException(msg=msg)

        # 值有效，返回原始值
        return value
