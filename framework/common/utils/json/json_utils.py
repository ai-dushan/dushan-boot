"""
JSON 工具类
==========
Role: 序列化/反序列化（支持 Pydantic）+ 路径取值 + 合法性校验
Deps: pydantic / starter_di
Called-by: 全局 Service 层
"""

import json
from typing import Any, TypeVar

from pydantic import BaseModel

from framework.starter_di.decorators.components import util

T = TypeVar("T")


@util
class JsonUtils:
    """JSON 工具类"""

    def to_json(self, obj: Any, indent: int | None = None) -> str:
        """序列化对象为 JSON 字符串 (支持 Pydantic 模型)"""
        try:
            if isinstance(obj, BaseModel):
                return obj.model_dump_json(indent=indent)
            return json.dumps(obj, ensure_ascii=False, indent=indent, default=str)
        except Exception as e:
            raise ValueError(f"JSON 序列化失败: {e}") from e

    def to_json_bytes(self, obj: Any) -> bytes:
        """序列化对象为 JSON 字节流"""
        return self.to_json(obj).encode("utf-8")

    def parse_obj(self, data: str | bytes, model: type[T]) -> T | None:
        """反序列化 JSON 到对象 (支持 Pydantic 模型和普通 dict)"""
        if not data:
            return None

        try:
            if isinstance(model, type) and issubclass(model, BaseModel):
                return model.model_validate_json(data)

            if isinstance(data, bytes):
                data = data.decode("utf-8")

            parsed = json.loads(data)

            if model is dict or model is list:
                return parsed

            return model(parsed)

        except Exception as e:
            raise ValueError(f"JSON 解析失败: {e}") from e

    def parse_list(self, data: str, model: type[T]) -> list[T]:
        """反序列化 JSON 数组"""
        if not data:
            return []

        try:
            from pydantic import TypeAdapter

            adapter = TypeAdapter(list[model])
            return adapter.validate_json(data)
        except ImportError:
            items = json.loads(data)
            if not isinstance(items, list):
                raise ValueError("JSON 内容不是列表")
            if issubclass(model, BaseModel):
                return [model.model_validate(i) for i in items]
            return items
        except Exception as e:
            raise ValueError(f"JSON 数组解析失败: {e}") from e

    def get_by_path(self, json_obj: dict, path: str, default: Any = None) -> Any:
        """通过点分路径获取值 (e.g. "user.info.id")"""
        if not json_obj or not path:
            return default

        try:
            current = json_obj
            for part in path.split("."):
                if isinstance(current, dict):
                    current = current.get(part)
                else:
                    return default

                if current is None:
                    return default
            return current
        except Exception:
            return default

    def is_valid_json(self, text: str) -> bool:
        """检查是否为合法 JSON"""
        if not text:
            return False
        try:
            json.loads(text)
            return True
        except ValueError:
            return False
