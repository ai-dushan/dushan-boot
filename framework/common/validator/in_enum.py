"""
枚举值范围校验器
===============
Role: 校验值是否在指定枚举范围内（支持标准 Enum.value + 自定义 BaseEnum.code）
Deps: ModelValidatorException / BaseEnum
Called-by: 状态/类型等枚举字段 VO 校验
"""
from enum import Enum
from typing import Any

from framework.common.enums.base_enum import BaseEnum
from framework.common.exception.exceptions.model_validator_exception import ModelValidatorException


class InEnum:
    """枚举值校验器"""

    @classmethod
    def require_in_enum(
            cls,
            field_name: str,
            value: Any,
            enum_class: type[Enum],
            error_msg: str | None = None,
    ) -> Any:
        """校验值是否在指定枚举范围内"""
        if value is None:
            return None

        expected_type = None
        is_base_dict_enum = issubclass(enum_class, BaseEnum)

        try:
            first_member = next(iter(enum_class))
            if is_base_dict_enum:
                if hasattr(first_member, "code"):
                    expected_type = type(first_member.code)
            else:
                if hasattr(first_member, "value"):
                    expected_type = type(first_member.value)
        except StopIteration:
            raise ValueError(f"无法校验空的枚举 {enum_class.__name__}")
        except Exception:
            expected_type = None

        converted_value = value
        if expected_type and not isinstance(value, expected_type):
            try:
                converted_value = expected_type(value)
            except (ValueError, TypeError):
                raise ModelValidatorException(
                    msg=error_msg
                        or f"字段 '{field_name}' 的值 '{value}' 无法转换为期望的类型 '{expected_type.__name__}'"
                )

        if is_base_dict_enum:
            if hasattr(enum_class, "is_valid_code"):
                is_valid = enum_class.is_valid_code(converted_value)
                if hasattr(enum_class, "get_codes"):
                    allowed_description = str(enum_class.get_codes())
                else:
                    allowed_description = f"{enum_class.__name__} 定义的 codes"
            else:
                return converted_value
        else:
            try:
                allowed_values = {member.value for member in enum_class}
                if allowed_values:
                    is_valid = converted_value in allowed_values
                    allowed_description = str(allowed_values)
                else:
                    return converted_value
            except Exception:
                return converted_value

        if not is_valid:
            raise ModelValidatorException(
                msg=error_msg or f"字段 '{field_name}' 的值 '{value}' 必须在 {allowed_description} 范围内"
            )

        return converted_value
