"""
大小写转换器
===========
Role: 递归将字典键在 camelCase ↔ snake_case 间转换
Deps: pydantic.alias_generators
Called-by: API 数据格式化
"""

from __future__ import annotations

from typing import Any, Callable

from pydantic.alias_generators import to_camel, to_snake

from framework.starter_di.decorators.components import util


@util
class CaseConverter:
    """大小写转换工具类"""

    def convert_keys(self, obj: Any, case_func: Callable[[str], str]) -> Any:
        """递归转换字典的键"""
        if isinstance(obj, list):
            return [self.convert_keys(i, case_func) for i in obj]
        if isinstance(obj, dict):
            return {
                (case_func(k) if isinstance(k, str) else k): self.convert_keys(
                    v, case_func
                )
                for k, v in obj.items()
            }
        return obj

    def deep_camel_keys(self, obj: Any) -> Any:
        """递归转换字典的键为驼峰命名"""
        return self.convert_keys(obj, to_camel)

    def deep_snake_keys(self, obj: Any) -> Any:
        """递归转换字典的键为蛇形命名"""
        return self.convert_keys(obj, to_snake)
