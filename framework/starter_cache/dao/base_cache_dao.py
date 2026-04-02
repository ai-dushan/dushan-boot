"""
缓存 DAO 基类 — 提供键值操作的通用封装。

职责：基于 prefix 构造缓存键，提供 get/set/delete/batch/clear/get_or_set 操作
依赖：CacheSerializer / CacheKeyResolver / StateManager
被调用：业务模块的具体 CacheDAO 子类
"""

import asyncio
from typing import Any, Generic, TypeVar

from loguru import logger
from redis.asyncio import Redis as AsyncRedis

from framework.starter_cache.enum.serializer_type import SerializerType
from framework.starter_cache.resolver.cache_key_resolver import CacheKeyResolver
from framework.starter_cache.serializer.cache_serializer import CacheSerializer
from framework.starter_cache.state.cache_state_keys import CACHE_CLIENT_KEY
from framework.starter_di.decorators.components import dao
from framework.starter_di.starter.di_bootstrap import get_state

T = TypeVar("T")


@dao()
class BaseCacheDAO(Generic[T]):
    """缓存 DAO 基类"""

    def __init__(
            self, prefix: str, entity_class: type | None = None, serializer_type: SerializerType = SerializerType.JSON
    ):
        self._prefix = prefix
        self._entity_class = entity_class
        self._serializer = CacheSerializer(serializer_type)
        self._key_resolver = CacheKeyResolver()
        self._loading_locks: dict[str, asyncio.Lock] = {}
        self._cache_client = None

    async def _get_client(self, cache_name: str = "default") -> AsyncRedis | None:
        """获取缓存客户端"""
        if self._cache_client:
            return self._cache_client

        cache_client = get_state(CACHE_CLIENT_KEY)
        if cache_client:
            self._cache_client = cache_client
            return cache_client

        logger.warning("【BaseCacheDAO】无法获取缓存客户端")
        return None

    def get_cache_key(self, identifier_key_part: str) -> str:
        """构造最终缓存键"""
        return f"{self._prefix}:{identifier_key_part}"

    async def get_value(self, key: str, cache_name: str = "default") -> Any | None:
        """获取缓存值"""
        client = await self._get_client(cache_name)
        if not client:
            return None

        key_part, _ = self._key_resolver.parse_key(key)
        full_key = self.get_cache_key(key_part)

        try:
            raw_data = await client.get(full_key)
            return self._serializer.deserialize(raw_data)
        except Exception:
            logger.error(f"获取缓存值失败 (前缀={self._prefix}, 键={key})")
            return None

    async def set_value(self, key: str, value: Any, timeout: int | None = None, cache_name: str = "default") -> bool:
        """设置缓存值"""
        client = await self._get_client(cache_name)
        if not client:
            return False

        key_part, ttl_from_key = self._key_resolver.parse_key(key)
        final_ttl = ttl_from_key if ttl_from_key is not None else timeout
        full_key = self.get_cache_key(key_part)

        try:
            serialized = self._serializer.serialize(value)
            if final_ttl is not None and final_ttl >= 0:
                return await client.set(full_key, serialized, ex=final_ttl if final_ttl > 0 else None)
            else:
                return await client.set(full_key, serialized)
        except Exception:
            logger.error(f"设置缓存值失败 (前缀={self._prefix}, 键={key})")
            return False

    async def delete_key(self, key: str, cache_name: str = "default") -> int:
        """删除缓存键"""
        client = await self._get_client(cache_name)
        if not client:
            return 0

        key_part, _ = self._key_resolver.parse_key(key)
        full_key = self.get_cache_key(key_part)

        try:
            return await client.delete(full_key)
        except Exception:
            logger.error(f"删除缓存键失败 (前缀={self._prefix}, 键={key})")
            return 0

    async def delete_batch(self, keys: list[str], cache_name: str = "default") -> int:
        """批量删除缓存键"""
        if not keys:
            return 0

        client = await self._get_client(cache_name)
        if not client:
            return 0

        keys_to_delete = []
        for key in keys:
            key_part, _ = self._key_resolver.parse_key(key)
            full_key = self.get_cache_key(key_part)
            keys_to_delete.append(full_key)

        try:
            if keys_to_delete:
                return await client.delete(*keys_to_delete)
            return 0
        except Exception:
            logger.error(f"批量删除缓存键失败 (前缀={self._prefix})")
            return 0

    async def clear_all(self, cache_name: str = "default") -> int:
        """清除所有与此前缀相关的缓存"""
        client = await self._get_client(cache_name)
        if not client:
            return 0

        pattern = f"{self._prefix}:*"

        try:
            keys_to_delete = []
            async for key in client.scan_iter(match=pattern, count=100):
                keys_to_delete.append(key)

            deleted_count = 0
            if keys_to_delete:
                chunk_size = 500
                for i in range(0, len(keys_to_delete), chunk_size):
                    chunk = keys_to_delete[i: i + chunk_size]
                    deleted_count += await client.delete(*chunk)
            return deleted_count
        except Exception:
            logger.error(f"清除所有缓存失败 (前缀={self._prefix})")
            return 0

    async def get_or_set(self, key: str, loader, timeout: int | None = None, cache_name: str = "default") -> Any:
        """获取缓存值，如果不存在则加载并设置"""
        cached_value = await self.get_value(key, cache_name)
        if cached_value is not None:
            return cached_value

        try:
            loaded_value = await loader()
            if loaded_value is not None:
                await self.set_value(key, loaded_value, timeout, cache_name)
            return loaded_value
        except Exception:
            logger.error(f"执行加载函数失败 (键 '{self._prefix}:{key}')")
            return None
