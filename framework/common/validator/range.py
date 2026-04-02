"""
数值范围校验器
=============
Role: 校验数值是否在 [min, max] 范围内（min/max 均可选）
Deps: ModelValidatorException
Called-by: 灵活的数值范围 VO 字段校验
"""
from typing import Any

from framework.common.exception.exceptions.model_validator_exception import ModelValidatorException


class Range:
    """数值范围校验器"""

    @classmethod
    def require_range(
            cls,
            field_name: str,
            value: Any,
            min_value: int | float | None = None,
            max_value: int | float | None = None,
            error_msg: str | None = None,
    ) -> Any:
        """校验数值是否在指定范围内"""
        if value is None:
            return value
        if not isinstance(value, (int, float)):
            raise ModelValidatorException(msg=f"{field_name} 必须是数值类型")
        if min_value is not None and value < min_value:
            raise ModelValidatorException(msg=error_msg or f"{field_name} 不能小于 {min_value}")
        if max_value is not None and value > max_value:
            raise ModelValidatorException(msg=error_msg or f"{field_name} 不能大于 {max_value}")
        return value
