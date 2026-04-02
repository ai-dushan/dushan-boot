"""
基础枚举类
=========
Role: 所有业务枚举的基类，支持 code/label 双向查找 + Pydantic/OpenAPI 集成
Deps: pydantic
Called-by: 所有继承 BaseEnum 的枚举类
"""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import GetCoreSchemaHandler, GetJsonSchemaHandler
from pydantic.json_schema import JsonSchemaValue
from pydantic_core import core_schema

_CODE_MAP: dict[type["BaseEnum"], dict[Any, "BaseEnum"]] = {}
_LABEL_MAP: dict[type["BaseEnum"], dict[str, "BaseEnum"]] = {}


class BaseEnum(Enum):
    """
    基础枚举类，支持 code 和 label 属性，并提供常用转换方法。
    """

    def __new__(cls, code: Any, label: str, *args):
        """
        核心构建逻辑：拦截枚举创建，完成赋值与索引构建
        """
        # 1. 创建枚举对象
        obj = object.__new__(cls)

        # 2. 将 _value_ 强制设为 code (实现 Enum == code 的关键)
        obj._value_ = code
        obj._label_ = label
        obj._extra_args_ = args

        # 3. 确保索引容器存在
        if cls not in _CODE_MAP:
            _CODE_MAP[cls] = {}
            _LABEL_MAP[cls] = {}

        # 4. 构建双向索引 (O(1) 查找基础)
        if code not in _CODE_MAP[cls]:
            _CODE_MAP[cls][code] = obj

        if label not in _LABEL_MAP[cls]:
            _LABEL_MAP[cls][label] = obj

        return obj

    @property
    def code(self) -> Any:
        """获取枚举编码"""
        return self._value_

    @property
    def label(self) -> str:
        """获取枚举标签"""
        return self._label_

    @property
    def extra(self) -> tuple:
        """获取定义的额外参数元组"""
        return self._extra_args_

    def get_arg(self, index: int, default=None) -> Any:
        """获取指定索引位置的额外参数值"""
        if 0 <= index < len(self._extra_args_):
            return self._extra_args_[index]
        return default

    @classmethod
    def get_by_code(cls, code: Any) -> "BaseEnum | None":
        """根据 code 获取枚举对象 (O(1))"""
        return _CODE_MAP.get(cls, {}).get(code)

    @classmethod
    def value_of(cls, code: Any) -> "BaseEnum | None":
        """根据 code 获取枚举对象 (get_by_code 的别名)"""
        return cls.get_by_code(code)

    @classmethod
    def get_by_label(cls, label: str) -> "BaseEnum | None":
        """根据 label 获取枚举对象 (O(1))"""
        return _LABEL_MAP.get(cls, {}).get(label)

    @classmethod
    def is_valid_code(cls, code: Any) -> bool:
        """快速检查 code 是否合法"""
        return code in _CODE_MAP.get(cls, {})

    @classmethod
    def get_codes(cls) -> set[Any]:
        """获取所有有效的 code 集合"""
        return set(_CODE_MAP.get(cls, {}).keys())

    @classmethod
    def get_arrays(cls) -> list[Any]:
        """获取所有有效的 code 列表 (get_codes 的列表版)"""
        return list(cls.get_codes())

    @classmethod
    def get_labels(cls) -> list[str]:
        """获取所有有效的 label 列表"""
        return list(_LABEL_MAP.get(cls, {}).keys())

    @classmethod
    def code_to_label(cls, target_code: Any) -> str | None:
        """根据 code 查找对应的 label"""
        member = cls.get_by_code(target_code)
        return member.label if member else None

    @classmethod
    def label_to_code(cls, target_label: str | None) -> Any | None:
        """根据 label 查找对应的 code"""
        if target_label is None or not isinstance(target_label, str):
            return None
        target_label = target_label.strip()
        if not target_label:
            return None
        member = cls.get_by_label(target_label)
        return member.code if member else None

    @classmethod
    def __get_pydantic_core_schema__(
        cls, source_type: Any, handler: GetCoreSchemaHandler
    ) -> core_schema.CoreSchema:
        """
        Pydantic 验证逻辑，允许入参为 code 值或枚举对象，统一转换为枚举对象
        """
        return core_schema.no_info_plain_validator_function(
            cls.validate,
            serialization=core_schema.plain_serializer_function_ser_schema(
                # 序列化时输出 code (例如: 返回给前端 1 而不是 UserType.MEMBER)
                lambda v: v.code if isinstance(v, BaseEnum) else v,
                return_schema=core_schema.any_schema(),
            ),
        )

    @classmethod
    def __get_pydantic_json_schema__(
        cls, core_schema_: core_schema.CoreSchema, handler: GetJsonSchemaHandler
    ) -> JsonSchemaValue:
        """
        OpenAPI 文档生成，让接口文档准确显示枚举的可选值列表 (enum: [1, 2])
        """
        first_item = next(iter(cls), None)
        json_type = (
            "integer" if first_item and isinstance(first_item.code, int) else "string"
        )
        return {
            "type": json_type,
            "enum": [item.code for item in cls],
            "description": f"可选值: {', '.join([f'{item.code}-{item.label}' for item in cls])}",
        }

    @classmethod
    def validate(cls, v):
        """验证函数，如果已经是对象，直接返回"""
        if isinstance(v, cls):
            return v
        if cls.is_valid_code(v):
            return cls.get_by_code(v)
        raise ValueError(f"无效的枚举值: {v}, 可选值: {cls.get_codes()}")

    def __str__(self) -> str:
        return str(self._value_)

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}.{self.name}: {self._value_}>"
