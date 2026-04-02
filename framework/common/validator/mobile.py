"""
手机号格式校验器
===============
Role: 校验 11 位手机号格式（正则 ^\d{11}$），空值放行
Deps: ModelValidatorException / GlobalErrorCodeConstants
Called-by: 用户注册 / 登录 / 通讯录 VO
"""
import re
from typing import Any

from framework.common.exception.constants.global_error_code_constants import GlobalErrorCodeConstants
from framework.common.exception.exceptions.model_validator_exception import ModelValidatorException


class Mobile:
    def __init__(self, field_name: str, error_msg: str):
        self.field_name = field_name
        self.error_msg = error_msg

    @classmethod
    def require_mobile(cls, field_name: str, value: Any, error_msg: str | None = None) -> str:
        if not isinstance(value, str):
            raise ModelValidatorException(
                error_code=GlobalErrorCodeConstants.VALIDATION_ERROR, msg=error_msg or f"{field_name} 必须为字符串类型"
            )

        # 先检查是否为空，如果为空则允许(因为可选字段可能为空)
        if value == "":
            return value

        # 使用更通用的手机号规则：允许所有11位数字手机号
        pattern = r"^\d{11}$"
        if not re.fullmatch(pattern, value):
            raise ModelValidatorException(
                msg=error_msg or f"{field_name} 格式不正确，应为 11 位手机号",
            )
        return value
