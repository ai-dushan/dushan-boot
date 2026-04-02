import hashlib
import inspect
import json
import re
from collections.abc import Callable
from functools import lru_cache
from typing import Any

from framework.common.exception.exceptions.illegal_argument_exception import IllegalArgumentException
from framework.starter_cache.exception.cache_error_code_constants import CacheErrorCodeConstants


class KeyBuilder:
    """键构建器 - 支持 {{param}} 语法"""

    PLACEHOLDER_PATTERN = re.compile(r"\{\{(\w+)\}\}")

    @staticmethod
    def build_key(key_template: str, args: tuple, kwargs: dict, param_names: list[str], skip_self: bool = True) -> str:
        """构建缓存键"""
        param_map: dict[str, Any] = {}

        # 处理位置参数（跳过 self/cls）
        start_idx = 0
        if skip_self and param_names and param_names[0] in ("self", "cls"):
            start_idx = 1
            param_names = param_names[1:]
            if args:
                args = args[1:]

        for i, name in enumerate(param_names):
            if i < len(args):
                param_map[name] = args[i]

        # 处理关键字参数
        param_map.update(kwargs)

        # 替换模板中的占位符
        result = key_template

        # 查找所有占位符
        placeholders = KeyBuilder.PLACEHOLDER_PATTERN.findall(key_template)

        for placeholder in placeholders:
            if placeholder not in param_map:
                raise IllegalArgumentException(
                    error_code=CacheErrorCodeConstants.CACHE_INVALID_PREFIX,
                    msg=(
                        f"键模板 '{key_template}' 中的占位符 '{{{{{placeholder}}}}}' "
                        f"在函数参数中未找到。可用参数: {list(param_map.keys())}"
                    ),
                )

            placeholder_str = f"{{{{{placeholder}}}}}"
            value = param_map[placeholder]

            # 智能序列化值
            serialized_value = KeyBuilder._serialize_value(value)
            result = result.replace(placeholder_str, serialized_value)

        return result

    @staticmethod
    def _serialize_value(value: Any) -> str:
        """智能序列化值为字符串"""
        if value is None:
            return "none"

        # 基本类型
        if isinstance(value, (str, int, float, bool)):
            return str(value)

        # 列表或元组
        if isinstance(value, (list, tuple)):
            return ",".join(str(v) for v in value)

        # 字典
        if isinstance(value, dict):
            # 排序键以确保一致性
            sorted_dict = {k: value[k] for k in sorted(value.keys())}
            return hashlib.md5(json.dumps(sorted_dict, sort_keys=True).encode()).hexdigest()[:8]

        # 对象：尝试使用 __str__ 或 hash
        try:
            return str(value)
        except Exception:
            return hashlib.md5(str(id(value)).encode()).hexdigest()[:8]

    @staticmethod
    @lru_cache(maxsize=256)
    def extract_param_names(func: Callable, skip_self: bool = True) -> tuple:
        """从函数中提取参数名称（带缓存优化）"""
        sig = inspect.signature(func)
        param_names = list(sig.parameters.keys())

        if skip_self and param_names and param_names[0] in ("self", "cls"):
            param_names = param_names[1:]

        return tuple(param_names)

    @staticmethod
    def build_default_key(func_name: str, args: tuple, kwargs: dict, skip_self: bool = True) -> str:
        """构建默认缓存键（当未提供模板时）"""
        key_parts = [func_name]

        # 处理位置参数（跳过 self/cls）
        start_idx = 1 if skip_self else 0
        key_parts.extend(KeyBuilder._serialize_value(arg) for arg in args[start_idx:])

        # 处理关键字参数（排序以确保一致性）
        key_parts.extend(f"{k}={KeyBuilder._serialize_value(v)}" for k, v in sorted(kwargs.items()))

        return ":".join(key_parts)

    @staticmethod
    def build_key_with_prefix(prefix: str, key_template: str | None, func: Callable, args: tuple, kwargs: dict) -> str:
        """构建带前缀的缓存键"""
        if key_template:
            param_names = list(KeyBuilder.extract_param_names(func, skip_self=False))
            cache_key = KeyBuilder.build_key(key_template, args, kwargs, param_names, skip_self=True)
        else:
            # 使用默认键构建
            cache_key = KeyBuilder.build_default_key(func.__name__, args, kwargs, skip_self=True)

        return f"{prefix}:{cache_key}" if prefix else cache_key

    @staticmethod
    def clear_cache():
        """清空签名缓存"""
        KeyBuilder.extract_param_names.cache_clear()
