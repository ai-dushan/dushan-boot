"""
集合/序列大小校验器
==================
Role: 校验序列/集合的 len() 在 [min_length, max_length] 范围内（支持 str/list/dict 等）
Deps: ModelValidatorException
Called-by: 标签列表/权限集合等有大小限制的 VO 字段
"""
from typing import Any

from framework.common.exception.exceptions.model_validator_exception import ModelValidatorException


class Size:
    def __init__(
            self,
            field_name: str,
            min_length: int | None = None,
            max_length: int | None = None,
            error_msg: str | None = None,
    ):
        if min_length is None and max_length is None:
            raise ValueError("必须指定 min_length 或 max_length 至少一个")
        self.field_name = field_name
        self.min_length = min_length
        self.max_length = max_length
        self.error_msg = error_msg

    @classmethod
    def require_size(
            cls,
            field_name: str,
            value: Any,
            min_length: int | None = None,
            max_length: int | None = None,
            error_msg: str | None = None,
    ) -> Any:
        if value is None or value == "":
            return value
        try:
            length = len(value)
        except TypeError:
            return value  # 非序列类型不校验

        if min_length is not None and length < min_length:
            msg = error_msg or f"字段 '{field_name}' 的长度不能小于 {min_length}，当前长度 {length}"
            raise ModelValidatorException(
                msg=msg,
            )
        if max_length is not None and length > max_length:
            msg = error_msg or f"字段 '{field_name}' 的长度不能超过 {max_length}，当前长度 {length}"
            raise ModelValidatorException(
                msg=msg,
            )
        return value
