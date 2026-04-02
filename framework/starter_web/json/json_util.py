import json
from datetime import date, datetime, time
from decimal import Decimal
from pathlib import Path
from uuid import UUID

from fastapi.responses import JSONResponse
from pydantic import BaseModel


class CustomJSONEncoder(json.JSONEncoder):
    # JS 安全整数范围
    _JS_SAFE_INT_MAX = 2 ** 53 - 1
    _JS_SAFE_INT_MIN = -(2 ** 53 - 1)

    def default(self, obj):
        # Pydantic 模型
        if isinstance(obj, BaseModel):
            return obj.model_dump()

        # 将 datetime 转换为毫秒级时间戳
        if isinstance(obj, datetime):
            return int(obj.timestamp() * 1000)
        # 将 date 与 time 转为 ISO 格式字符串
        if isinstance(obj, date):
            return obj.isoformat()
        if isinstance(obj, time):
            return obj.isoformat()

        # 常见不可 JSON 序列化类型
        if isinstance(obj, (UUID, Path)):
            return str(obj)
        if isinstance(obj, Decimal):
            return str(obj)
        if isinstance(obj, (set, tuple)):
            return list(obj)

        return super().default(obj)

    def encode(self, obj):
        # 递归处理嵌套结构中的大整数（避免原地修改）
        processed = self._process_nested(obj)
        return super().encode(processed)

    def _process_nested(self, obj):
        if isinstance(obj, dict):
            result = {}
            for key, value in obj.items():
                if (
                        isinstance(value, int)
                        and not isinstance(value, bool)
                        and (value > self._JS_SAFE_INT_MAX or value < self._JS_SAFE_INT_MIN)
                ):
                    result[key] = str(value)
                elif isinstance(value, (dict, list)):
                    result[key] = self._process_nested(value)
                else:
                    result[key] = value
            return result
        elif isinstance(obj, list):
            result = []
            for item in obj:
                if (
                        isinstance(item, int)
                        and not isinstance(item, bool)
                        and (item > self._JS_SAFE_INT_MAX or item < self._JS_SAFE_INT_MIN)
                ):
                    result.append(str(item))
                elif isinstance(item, (dict, list)):
                    result.append(self._process_nested(item))
                else:
                    result.append(item)
            return result
        return obj


class CustomJSONResponse(JSONResponse):
    def render(self, content) -> bytes:
        return json.dumps(content, cls=CustomJSONEncoder, ensure_ascii=False).encode("utf-8")
