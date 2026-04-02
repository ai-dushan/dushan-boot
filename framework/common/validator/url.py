"""
URL / 主机名格式校验器
====================
Role: 校验完整 URL（http/https/IPv4/IPv6）或纯主机名格式（含 localhost）
Deps: ModelValidatorException
Called-by: 回调地址 / 外部服务端点 / S3 Endpoint 等 VO 字段
"""
import re
from typing import Any

from framework.common.exception.exceptions.model_validator_exception import ModelValidatorException

_FULL_URL_PATTERN = re.compile(
    r"^https?://"  # http 或 https
    r"(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+(?:[A-Z]{2,63}|[A-Z0-9-]{2,63}\.?)|"  # 域名
    r"localhost|"  # localhost
    r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}|"  # IPv4
    r"\[[A-F0-9:]+])"  # IPv6 (方括号包裹)
    r"(?::\d+)?"  # 可选端口
    r"(?:/?|[/?]\S*)?$",  # 可选路径/查询
    re.IGNORECASE,
)

_HOSTNAME_PATTERN = re.compile(
    r"^(?=.{1,253}$)"
    r"([a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)*"
    r"([a-zA-Z0-9][a-zA-Z0-9-]{0,61}[a-zA-Z0-9])$"
)


class URL:
    """
    Pydantic V2 “URL 或主机名格式” 校验装饰器类。
    提供类装饰器用法，也支持手动调用 require_url 进行校验。
    """

    def __init__(self, field_name: str, error_msg: str):
        """
        初始化校验器。
        :param field_name: 要验证的字段名。
        :param error_msg: 验证失败时使用的自定义错误信息。
        """
        self.field_name = field_name
        self.error_msg = error_msg

    @classmethod
    def require_url(cls, field_name: str, value: Any, error_msg: str | None = None) -> Any:
        """
        通用的URL或主机名校验方法，可在任意 Pydantic field_validator 中复用。
        :param field_name: 字段名，用于当 error_msg 未提供时，构建默认的错误提示。
        :param value: 待校验的值。
        :param error_msg: 自定义错误消息；若为 None，则会使用基于 field_name 的默认提示。
        :return: 校验通过的字符串值。
        :raises: ModelValidatorException 如果校验失败。
        """
        # 如果值不是字符串类型，则不进行校验，直接返回（Pydantic 的类型注解会处理类型错误）
        if not isinstance(value, str):
            raise ModelValidatorException(msg="字段类型错误。")

        # 去除首尾空格
        value_str = value.strip()

        # 如果去除空格后为空字符串，则认为无效
        if not value_str:
            # 如果外部传入了错误消息模板，则使用它，否则使用默认消息
            msg = error_msg or f"字段 '{field_name}' 的值不能为空，且必须是有效的URL或主机名。"
            raise ModelValidatorException(
                msg=msg,
            )

        if _FULL_URL_PATTERN.match(value_str):
            return value_str  # 是合法的完整URL，校验通过

        # 校验第二步：如果不是完整URL，尝试匹配主机名 (例如 example.com, sub.example.co.uk, localhost, 或者七牛云域名)
        # 注意: "localhost" 是一个特殊但常见的主机名
        if value_str.lower() == "localhost":
            return value_str  # localhost 校验通过

        if "." not in value_str:
            msg = error_msg or (f"字段 '{field_name}' 的值 '{value_str}' 不是一个有效的URL或主机名 (缺少'.')。")
            raise ModelValidatorException(
                msg=msg,
            )

        if _HOSTNAME_PATTERN.match(value_str):
            # 针对纯数字的IP地址且不带协议头的场景：
            # 如果一个值像 "1.2.3.4" 这样，它通不过上面的 full_url_pattern (因为它没有 http(s)://)
            # 它也可能通不过 hostname_pattern，取决于顶级标签是否允许纯数字 (例如 "123.com" vs "com.123")
            # RFC标准通常不允许顶级域名是纯数字。
            # 对于S3 endpoint这类场景，主机名部分通常是符合标准的域名。
            # 如果主机名结构符合，则认为校验通过。
            return value_str  # 是合法的主机名，校验通过

        # 如果两种校验都未通过
        msg = error_msg or (
            f"字段 '{field_name}' 的值 '{value_str}' 不是一个有效的URL (例如 http://example.com) 或主机名 (例如 "
            f"example.com)。"
        )
        raise ModelValidatorException(
            msg=msg,
        )
