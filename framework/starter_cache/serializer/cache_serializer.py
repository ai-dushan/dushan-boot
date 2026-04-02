import datetime
import json
import pickle
from decimal import Decimal
from enum import Enum
from typing import Any

from loguru import logger
from pydantic import BaseModel

from framework.starter_cache.enum.serializer_type import SerializerType
from framework.starter_cache.exception.cache_error_code_constants import CacheErrorCodeConstants
from framework.starter_cache.exception.cache_exception import CacheSerializationError


class CacheSerializer:
    """缓存序列化/反序列化处理器"""

    def __init__(self, serializer_type: SerializerType = SerializerType.JSON, allow_unsafe_pickle: bool = False):
        self._serializer_type = serializer_type
        self._allow_unsafe_pickle = allow_unsafe_pickle

    @staticmethod
    def _json_default(obj: Any) -> Any:
        """JSON 序列化特殊类型处理"""
        if isinstance(obj, BaseModel):
            return obj.model_dump(mode="json")
        elif isinstance(obj, (set, frozenset)):
            return list(obj)
        elif hasattr(obj, "__table__"):
            # SQLAlchemy DeclarativeBase 模型
            result = {}
            for col in obj.__table__.columns:
                val = getattr(obj, col.key, None)
                if isinstance(val, datetime.datetime):
                    result[col.key] = val.isoformat()
                elif isinstance(val, datetime.date):
                    result[col.key] = val.isoformat()
                elif isinstance(val, Enum):
                    result[col.key] = val.value
                elif isinstance(val, Decimal):
                    result[col.key] = str(val)
                else:
                    result[col.key] = val
            return result
        elif isinstance(obj, datetime.datetime):
            return obj.isoformat()
        elif isinstance(obj, datetime.date):
            return obj.isoformat()
        elif isinstance(obj, Decimal):
            return str(obj)
        elif isinstance(obj, Enum):
            return obj.value
        elif isinstance(obj, bytes):
            return obj.decode("utf-8", errors="replace")
        raise TypeError(f"类型 {type(obj)} 不支持 JSON 序列化")

    def serialize(self, value: Any) -> bytes:
        """序列化 Python 对象"""
        try:
            if self._serializer_type == SerializerType.PICKLE:
                if not self._allow_unsafe_pickle:
                    raise CacheSerializationError(
                        error_code=CacheErrorCodeConstants.CACHE_PICKLE_DISABLED,
                    )
                return pickle.dumps(value)
            elif self._serializer_type == SerializerType.JSON:
                json_string = json.dumps(value, ensure_ascii=False, default=self._json_default, separators=(",", ":"))
                return json_string.encode("utf-8")
            else:
                raise CacheSerializationError(
                    error_code=CacheErrorCodeConstants.CACHE_UNSUPPORTED_SERIALIZER,
                    msg=f"不支持的序列化类型: {self._serializer_type}",
                )
        except CacheSerializationError:
            raise
        except Exception as e:
            raise CacheSerializationError(
                error_code=CacheErrorCodeConstants.CACHE_SERIALIZATION_FAILED,
                msg=f"对象序列化失败: {e}",
            )

    def deserialize(self, raw_data: str | bytes | None) -> Any:
        """反序列化为 Python 对象"""
        if raw_data is None:
            return None

        try:
            if self._serializer_type == SerializerType.PICKLE:
                if not isinstance(raw_data, bytes):
                    raise TypeError(f"Pickle 反序列化需要 bytes 类型")
                if not self._allow_unsafe_pickle:
                    raise CacheSerializationError(
                        error_code=CacheErrorCodeConstants.CACHE_PICKLE_DISABLED,
                    )
                return pickle.loads(raw_data)
            elif self._serializer_type == SerializerType.JSON:
                if isinstance(raw_data, bytes):
                    json_string = raw_data.decode("utf-8")
                elif isinstance(raw_data, str):
                    json_string = raw_data
                else:
                    raise TypeError(f"JSON 反序列化需要 str 或 bytes 类型")
                return json.loads(json_string)
            else:
                raise CacheSerializationError(
                    error_code=CacheErrorCodeConstants.CACHE_UNSUPPORTED_SERIALIZER,
                    msg=f"不支持的反序列化类型: {self._serializer_type}",
                )
        except CacheSerializationError:
            raise
        except Exception as e:
            logger.error(f"【CacheSerializer】缓存数据反序列化失败 (类型: {self._serializer_type.value})")
            raise CacheSerializationError(
                error_code=CacheErrorCodeConstants.CACHE_DESERIALIZATION_FAILED,
                msg=f"缓存数据反序列化失败: {e}",
            )
