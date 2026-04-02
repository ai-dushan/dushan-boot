"""
校验工具类
=========
Role: 手机号/邮箱/URL/XML NCName 格式校验 + 对象非空校验
Deps: starter_di
Called-by: Service 层数据校验
"""
import re
from typing import Any

from framework.starter_di.decorators.components import util


@util
class ValidationUtils:
    """校验工具类"""

    # 编译正则表达式（类级别，避免重复编译）
    _EMAIL_RE = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9]+\.[a-zA-Z0-9-.]+$")
    _URL_RE = re.compile(r"^(https?|ftp|file)://[^\s]+$")
    _XML_NCNAME_RE = re.compile(r"^[a-zA-Z_][\-.\d_a-zA-Z$]*$")

    _MOBILE_RE = re.compile(
        r"^(?:"
        r"134[0-8]\d{7}|1(?:3[5-9]|47|48|5[0-27-9]|7[28]|8[2-478]|9[578])\d{8}|"  # 移动
        r"13[0-2]\d{8}|1(?:3[56]|45|46|5[56]|6[67]|7[156]|8[56]|9[6])\d{8}|"  # 联通
        r"133\d{8}|1(?:3[34]|49|53|7[347]|8[019]|9[0139])\d{8}|"  # 电信
        r"16[257]\d{8}|17[01]\d{8}|"  # 虚拟运营商
        r"192\d{8}"  # 广电
        r")$"
    )

    @staticmethod
    def validate_mobile(mobile: str) -> bool:
        """校验中国大陆手机号（号段规则）。"""
        if len(mobile) != 11:
            return False
        return ValidationUtils._MOBILE_RE.fullmatch(mobile) is not None

    @staticmethod
    def validate_email(email: str) -> bool:
        """校验邮箱格式。"""
        return ValidationUtils._EMAIL_RE.fullmatch(email or "") is not None

    @staticmethod
    def is_url(url: str) -> bool:
        """校验 URL 格式。"""
        return ValidationUtils._URL_RE.fullmatch(url or "") is not None

    @staticmethod
    def is_xml_ncname(value: str) -> bool:
        """校验字符串是否符合 XML NCName（简化版）。"""
        return ValidationUtils._XML_NCNAME_RE.fullmatch(value or "") is not None

    @staticmethod
    def validate(obj: Any) -> None:
        """做一个轻量校验：None 检查 + 可选的对象自校验。"""
        if obj is None:
            raise ValueError("验证对象不能为None")

        annotations = getattr(obj, "__annotations__", None)
        if isinstance(annotations, dict) and annotations:
            for field_name in annotations.keys():
                if not hasattr(obj, field_name) or getattr(obj, field_name) is None:
                    raise ValueError(f"缺少必要字段: {field_name}")

        validate_method = getattr(obj, "validate", None)
        if callable(validate_method):
            validate_method()
