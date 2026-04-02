"""
日期时间格式校验器
=================
Role: 校验日期字符串是否符合指定格式 + 解析逗号分隔的时间范围
Deps: ModelValidatorException / DateUtils / DateTimeSettings
Called-by: 查询 VO 中的 createTime / dateRange 等日期字段
"""

from datetime import datetime
from typing import Any

from framework.common.config.env_loader import EnvLoader
from framework.common.exception.exceptions.model_validator_exception import ModelValidatorException
from framework.common.utils.date.date_utils import DateUtils
from server.config.datetime_settings import DateTimeSettings


class DateTimeFormat:
    _date_utils = DateUtils()
    _settings: DateTimeSettings | None = None

    @classmethod
    def _get_settings(cls) -> DateTimeSettings:
        if cls._settings is None:
            cls._settings = EnvLoader.get_config(DateTimeSettings)
        return cls._settings

    def __init__(
        self,
        field_name: str | None = None,
        is_comma_separated_range: bool = False,
        pattern: str = "",
        fallback_patterns: list[str] | None = None,
    ):
        if is_comma_separated_range and not field_name:
            raise ValueError("当 is_comma_separated_range=True 时, 必须提供 field_name")

        self.field_name = field_name
        self.is_comma_separated_range = is_comma_separated_range
        self.pattern = pattern
        self.fallback_patterns = fallback_patterns or []

    @classmethod
    def require_datetime_format(
        cls, field_name: str, value: Any, patterns: list[str], error_msg: str | None = None
    ) -> Any:
        if not isinstance(value, str):
            return value
        for pat in patterns:
            try:
                cls._date_utils.parse_datetime(value, pat)
                return value  # 保留原始值
            except ValueError:
                continue
        msg = error_msg or f"值 '{value}' 不符合任何指定的格式：{patterns}"
        raise ModelValidatorException(msg=msg)

    @classmethod
    def parse_comma_separated_range(
        cls,
        input_value: str | None,
    ) -> list[datetime] | None:
        if not input_value or not isinstance(input_value, str) or not input_value.strip():
            return None

        pattern = cls._get_settings().format

        parts = input_value.split(",")
        if len(parts) != 2:
            raise ValueError(f"输入值 '{input_value}' 必须包含由逗号分隔的两个时间点")

        start_str = parts[0].strip()
        end_str = parts[1].strip()

        try:
            start_dt = cls._date_utils.parse_datetime(start_str, pattern)
            end_dt = cls._date_utils.parse_datetime(end_str, pattern)
            return [start_dt, end_dt]
        except ValueError as e:
            raise ValueError(f"无法解析日期时间范围 '{input_value}' 中的部分: {e}") from e
        except Exception as e:
            raise ValueError(f"解析日期时间范围 '{input_value}' 时发生意外错误: {e}") from e
