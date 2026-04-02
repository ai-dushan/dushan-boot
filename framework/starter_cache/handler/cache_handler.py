"""
缓存操作处理器 — 封装 Redis 读写操作。

职责：提供 get/set/delete/get_or_set/batch_delete/incr/exists/expire/ttl 等缓存操作
依赖：CacheManager / CacheKeyRegistry / CacheSerializer
被调用：Service 层 / CacheWarmer / CacheDecorator
"""

import asyncio
from collections.abc import Awaitable, Callable
from typing import Any

from loguru import logger
from redis.asyncio import Redis as AsyncRedis
from redis.exceptions import RedisError

from framework.common.exception.exceptions.illegal_argument_exception import IllegalArgumentException
from framework.starter_cache.enum.serializer_type import SerializerType
from framework.starter_cache.exception.cache_error_code_constants import CacheErrorCodeConstants
from framework.starter_cache.manager.cache_manager import CacheManager
from framework.starter_cache.resolver.cache_key_resolver import CacheKeyResolver
from framework.starter_cache.serializer.cache_serializer import CacheSerializer
from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject

# 空值缓存占位符
_NULL_PLACEHOLDER = "__CACHE_NULL__"


@framework
class CacheHandler:
    """缓存操作处理器"""

    _cache_manager: CacheManager = Inject()

    def __init__(self, serializer_type: SerializerType = SerializerType.JSON):
        self._serializer = CacheSerializer(serializer_type)
        self._key_resolver = CacheKeyResolver()
        self._loading_locks: dict[str, asyncio.Lock] = {}
        self._null_value_enabled = False
        self._null_value_ttl = 60

    def configure_null_value_cache(self, enabled: bool, ttl: int = 60) -> None:
        """配置空值缓存防穿透"""
        self._null_value_enabled = enabled
        self._null_value_ttl = ttl
        if enabled:
            logger.info(f"【CacheHandler】空值缓存防穿透已启用, TTL={ttl}s")

    @staticmethod
    def get_cache_key(prefix: str, identifier_key_part: str) -> str:
        """构造最终缓存键"""
        if not prefix or not isinstance(prefix, str):
            raise IllegalArgumentException(
                error_code=CacheErrorCodeConstants.CACHE_INVALID_PREFIX,
                msg=f"无效的缓存前缀: {prefix}",
            )
        return f"{prefix}:{identifier_key_part}"

    async def _get_client(self, cache_name: str) -> AsyncRedis | None:
        """获取缓存客户端"""
        client = await self._cache_manager.get_async_client(cache_name)
        if client is None:
            logger.warning(f"【CacheHandler】获取缓存 '{cache_name}' 的客户端失败")
        return client

    async def set_value(
            self,
            prefix: str,
            identifier: str,
            value: Any,
            timeout: int | None = None,
            cache_name: str = "default",
    ) -> bool:
        """设置缓存值"""
        client = await self._get_client(cache_name)
        if not client:
            return False

        key_part, ttl_from_key = self._key_resolver.parse_key(identifier)
        final_ttl = ttl_from_key if ttl_from_key is not None else timeout
        full_key = self.get_cache_key(prefix, key_part)

        try:
            serialized = self._serializer.serialize(value)
            if final_ttl is not None and final_ttl >= 0:
                return await client.set(full_key, serialized, ex=final_ttl if final_ttl > 0 else None)
            else:
                return await client.set(full_key, serialized)
        except RedisError as e:
            logger.error(f"【CacheHandler】设置缓存键 '{full_key}' 失败: {e}")
            return False

    async def get_value(
            self, prefix: str, identifier: str, cache_name: str = "default"
    ) -> Any | None:
        """获取缓存值"""
        client = await self._get_client(cache_name)
        if not client:
            return None

        key_part, _ = self._key_resolver.parse_key(identifier)
        full_key = self.get_cache_key(prefix, key_part)

        try:
            raw_data = await client.get(full_key)

            if self._null_value_enabled and raw_data == _NULL_PLACEHOLDER:
                logger.debug(f"【CacheHandler】命中空值缓存: {full_key}")
                return None

            return self._serializer.deserialize(raw_data)
        except RedisError as e:
            logger.error(f"【CacheHandler】获取缓存键 '{full_key}' 失败: {e}")
            return None

    async def delete_key(
            self, prefix: str, identifier: str, cache_name: str = "default"
    ) -> int:
        """删除缓存键"""
        client = await self._get_client(cache_name)
        if not client:
            return 0

        key_part, _ = self._key_resolver.parse_key(identifier)
        full_key = self.get_cache_key(prefix, key_part)

        try:
            return await client.delete(full_key)
        except Exception:
            logger.error(f"【CacheHandler】删除缓存键 '{full_key}' 失败")
            return 0

    async def get_or_set(
            self,
            prefix: str,
            identifier: str,
            loader: Callable[[], Awaitable[Any]],
            timeout: int | None = None,
            cache_name: str = "default",
    ) -> Any:
        """缓存穿透处理（支持空值缓存防穿透）"""
        client = await self._get_client(cache_name)
        if not client:
            try:
                return await loader()
            except Exception:
                logger.error(f"【CacheHandler】执行加载函数失败 (键 '{prefix}:{identifier}')")
                return None

        key_part, ttl_from_key = self._key_resolver.parse_key(identifier)
        final_ttl = ttl_from_key if ttl_from_key is not None else timeout
        full_key = self.get_cache_key(prefix, key_part)

        try:
            raw_data = await client.get(full_key)

            if self._null_value_enabled and raw_data == _NULL_PLACEHOLDER:
                return None

            if raw_data is not None:
                return self._serializer.deserialize(raw_data)
        except Exception:
            logger.error(f"【CacheHandler】获取缓存值失败 (键 '{full_key}')")

        try:
            loaded_value = await loader()
        except Exception:
            logger.error(f"【CacheHandler】执行加载函数失败 (键 '{prefix}:{identifier}')")
            return None

        if loaded_value is not None:
            await self.set_value(prefix, identifier, loaded_value, final_ttl, cache_name)
        elif self._null_value_enabled:
            try:
                await client.set(full_key, _NULL_PLACEHOLDER, ex=self._null_value_ttl)
            except RedisError:
                logger.error(f"【CacheHandler】设置空值缓存失败: {full_key}")

        return loaded_value

    async def batch_delete(
            self,
            prefix: str,
            identifiers: list[str] | None = None,
            fuzzy: bool = False,
            cache_name: str = "default",
    ) -> int:
        """批量删除键"""
        client = await self._get_client(cache_name)
        if not client:
            return 0

        keys_to_delete: list[str | bytes] = []
        try:
            if fuzzy:
                if not prefix:
                    raise IllegalArgumentException(
                        error_code=CacheErrorCodeConstants.CACHE_DELETE_REQUIRES_PREFIX,
                    )
                pattern = f"{prefix}:*"
                async for key in client.scan_iter(match=pattern, count=100):
                    keys_to_delete.append(key)
            elif identifiers:
                for identifier in identifiers:
                    key_part, _ = self._key_resolver.parse_key(identifier)
                    key = self.get_cache_key(prefix, key_part)
                    keys_to_delete.append(key)
            else:
                return 0

            if not keys_to_delete:
                return 0

            deleted_count = 0
            chunk_size = 500
            for i in range(0, len(keys_to_delete), chunk_size):
                chunk = keys_to_delete[i: i + chunk_size]
                async with client.pipeline(transaction=False) as pipe:
                    pipe.delete(*chunk)
                    results = await pipe.execute()
                    deleted_count += results[0] if results else 0
            return deleted_count
        except Exception:
            logger.error(f"【CacheHandler】批量删除失败 (前缀 '{prefix}')")
            return 0

    async def incr_value(
            self, prefix: str, identifier: str, amount: int = 1, cache_name: str = "default"
    ) -> int | None:
        """原子增加值"""
        client = await self._get_client(cache_name)
        if not client:
            return None

        key_part, _ = self._key_resolver.parse_key(identifier)
        full_key = self.get_cache_key(prefix, key_part)

        try:
            return await client.incrby(full_key, amount)
        except Exception:
            logger.error(f"【CacheHandler】INCRBY 失败 (键 '{full_key}')")
            return None

    async def exists(
            self, prefix: str, identifier: str, cache_name: str = "default"
    ) -> bool:
        """检查键是否存在"""
        client = await self._get_client(cache_name)
        if not client:
            return False

        key_part, _ = self._key_resolver.parse_key(identifier)
        full_key = self.get_cache_key(prefix, key_part)

        try:
            return await client.exists(full_key) > 0
        except Exception:
            logger.error(f"【CacheHandler】EXISTS 失败 (键 '{full_key}')")
            return False

    async def expire(
            self, prefix: str, identifier: str, ttl: int, cache_name: str = "default"
    ) -> bool:
        """设置键的过期时间"""
        client = await self._get_client(cache_name)
        if not client:
            return False

        key_part, _ = self._key_resolver.parse_key(identifier)
        full_key = self.get_cache_key(prefix, key_part)

        try:
            return await client.expire(full_key, ttl)
        except Exception:
            logger.error(f"【CacheHandler】EXPIRE 失败 (键 '{full_key}')")
            return False

    async def ttl(self, prefix: str, identifier: str, cache_name: str = "default") -> int:
        """获取键的剩余过期时间(秒)，-1 表示永不过期，-2 表示不存在"""
        client = await self._get_client(cache_name)
        if not client:
            return -2

        key_part, _ = self._key_resolver.parse_key(identifier)
        full_key = self.get_cache_key(prefix, key_part)

        try:
            return await client.ttl(full_key)
        except Exception:
            logger.error(f"【CacheHandler】TTL 失败 (键 '{full_key}')")
            return -2
