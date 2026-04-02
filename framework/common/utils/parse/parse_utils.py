"""
解析工具类
=========
Role: 安全类型转换（str→int/float/bool/list）
Deps: starter_di
Called-by: 配置解析 / 参数预处理
"""
from typing import Any

from framework.starter_di.decorators.components import util


@util
class ParseUtils:
    """解析工具类"""

    _TRUE_VALUES: set[str] = {"true", "yes", "1", "y", "t", "on"}
    _FALSE_VALUES: set[str] = {"false", "no", "0", "n", "f", "off"}

    def strip_empty(self, value: Any) -> Any | None:
        """如果值为空字符串则返回 None，否则原样返回"""
        return None if value == "" else value

    def to_int(self, value: Any, default: int | None = None) -> int | None:
        """安全转换为整数"""
        if value == "" or value is None:
            return default
        try:
            return int(value)
        except (ValueError, TypeError):
            return default

    def to_float(self, value: Any, default: float | None = None) -> float | None:
        """安全转换为浮点数"""
        if value == "" or value is None:
            return default
        try:
            return float(value)
        except (ValueError, TypeError):
            return default

    def to_bool(self, value: Any) -> bool | None:
        """安全转换为布尔值（支持: true/1/yes/on → True, false/0/no/off → False）"""
        if value is None or value == "":
            return None
        if isinstance(value, bool):
            return value

        val_str = str(value).lower()
        if val_str in self._TRUE_VALUES:
            return True
        if val_str in self._FALSE_VALUES:
            return False
        return None

    def to_list(self, value: Any, delimiter: str = ",") -> list[str]:
        """将字符串按分隔符切分为列表，自动去除空白项"""
        if value is None or value == "":
            return []

        if isinstance(value, list):
            return [str(x) for x in value]

        return [item.strip() for item in str(value).split(delimiter) if item.strip()]
