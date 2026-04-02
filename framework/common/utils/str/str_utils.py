"""
字符串工具类
===========
Role: 子串提取 / 截断 / 驼峰↔蛇形 / 分割转换
Deps: starter_di
Called-by: 全局 Service / Controller 层
"""
import re
from collections.abc import Callable
from typing import Any

from framework.starter_di.decorators.components import util


@util
class StrUtils:
    """字符串工具类"""

    def find_all_between(self, content: str, start: str, end: str) -> list[str]:
        """提取被 start 和 end 包围的所有内容"""
        if not content:
            return []
        pattern = f"{re.escape(start)}(.*?){re.escape(end)}"
        return re.findall(pattern, content, flags=re.DOTALL)

    def remove_line_contains(self, content: str, keyword: str) -> str:
        """移除包含指定关键词的行"""
        if not content or not keyword:
            return content
        return "\n".join(line for line in content.splitlines() if keyword not in line)

    def sub_before(self, string: str, separator: str, include_separator: bool = False) -> str:
        """截取分隔符之前的内容"""
        if not string:
            return ""

        index = string.find(separator)
        if index == -1:
            return string
        end_idx = index + len(separator) if include_separator else index
        return string[:end_idx]

    def truncate(self, s: str, max_length: int, ellipsis: str = "...") -> str:
        """截断字符串并添加省略号"""
        if not s or len(s) <= max_length:
            return s
        return s[: max_length - len(ellipsis)] + ellipsis

    @staticmethod
    def to_camel_case(snake_str: str) -> str:
        """蛇形转驼峰 (user_name -> userName)"""
        if not snake_str or "_" not in snake_str:
            return snake_str

        parts = snake_str.split("_")
        return parts[0] + "".join(x.title() for x in parts[1:])

    @staticmethod
    def to_snake_case(camel_str: str) -> str:
        """驼峰转蛇形 (userName -> user_name)"""
        pattern = re.compile(r"(?<!^)(?=[A-Z])")
        return pattern.sub("_", camel_str).lower()

    @staticmethod
    def deep_transform_keys(data: Any, transform_func: Callable[[str], str]) -> Any:
        """递归转换字典 Key"""
        if isinstance(data, dict):
            return {
                transform_func(k) if isinstance(k, str) else k: StrUtils.deep_transform_keys(v, transform_func)
                for k, v in data.items()
            }
        if isinstance(data, list):
            return [StrUtils.deep_transform_keys(item, transform_func) for item in data]
        return data

    def to_list(self, value: str, separator: str = ",") -> list[str]:
        """字符串分割为列表，并自动去除空白项"""
        if not value:
            return []
        return [x.strip() for x in value.split(separator) if x.strip()]

    def to_int_list(self, value: str, separator: str = ",") -> list[int]:
        """字符串分割为整数列表"""
        if not value:
            return []
        try:
            return [int(x.strip()) for x in value.split(separator) if x.strip()]
        except ValueError:
            return []

    def to_int_set(self, value: str, separator: str = ",") -> set[int]:
        """字符串分割为整数集合"""
        return set(self.to_int_list(value, separator))

    @staticmethod
    def split_to_integer_list(value: str, separator: str = ",") -> list[int]:
        """字符串分割为整数列表（静态方法，用于 Controller 层批量删除场景）"""
        if not value:
            return []
        try:
            return [int(x.strip()) for x in value.split(separator) if x.strip()]
        except ValueError:
            return []

    @staticmethod
    def escape_like(value: str) -> str:
        """转义 SQL LIKE/ILIKE 通配符，防止通配符注入"""
        if not value:
            return value
        return value.replace("%", r"\%").replace("_", r"\_")
