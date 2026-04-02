"""
字典工具类
=========
Role: multimap 展平、KV 转换、安全取值
Deps: starter_di
Called-by: Service 层数据组装
"""

from collections.abc import Collection, Iterable
from typing import Any, TypeVar

from framework.starter_di.decorators.components import util

K = TypeVar("K")
V = TypeVar("V")


@util
class MapUtils:
    """字典工具类"""

    @staticmethod
    def flatten_multimap_values(
        multimap: dict[K, Collection[V]], keys: Iterable[K]
    ) -> list[V]:
        """从字典中获取多个 key 对应的 value 集合，并展平为一个列表"""
        result = []
        for k in keys:
            if values := multimap.get(k):
                result.extend(values)
        return result

    @staticmethod
    def to_dict(key_values: Iterable[Any]) -> dict[Any, Any]:
        """将对象列表转换为字典"""
        return {item.key: item.value for item in key_values}

    @staticmethod
    def get_as_str(data: dict[Any, Any], key: Any, default: str = "") -> str:
        """安全地获取字符串值"""
        val = data.get(key)
        return str(val) if val is not None else default
