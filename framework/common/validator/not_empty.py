"""
非空值校验器
===========
Role: 校验字段不为 None 且不为空（len > 0），支持 str/list/tuple/dict/set 等
Deps: ModelValidatorException
Called-by: 必填列表/集合 VO 字段（如标签列表、权限集合）
"""
from typing import Any

from framework.common.exception.exceptions.model_validator_exception import ModelValidatorException


class NotEmpty:
    @classmethod
    def require_not_empty(cls, field_name: str, value: Any, error_msg: str | None = None) -> Any:
        final_error_msg = error_msg or f"字段 '{field_name}' 不能为空值"

        if value is None:
            raise ModelValidatorException(
                msg=final_error_msg,
            )

        if isinstance(value, (str, list, tuple, dict, set)):
            if len(value) == 0:
                raise ModelValidatorException(
                    msg=final_error_msg,
                )
        # 对于其他支持 __len__ 的类型，也检查其长度
        elif hasattr(value, "__len__") and not isinstance(value, (int, float, bool)):  # 排除数值和布尔类型
            try:
                if len(value) == 0:
                    raise ModelValidatorException(
                        msg=final_error_msg,
                    )
            except TypeError:
                pass

        return value
