from typing import Literal

from loguru import logger
from redis.asyncio import Redis as AsyncRedis
from redis.exceptions import RedisError

from framework.starter_cache.manager.cache_manager import CacheManager
from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject


@framework
class RedisSetOperations:
    """Redis Set 数据结构操作 — 从 CacheHandler 独立拆分"""

    _cache_manager: CacheManager = Inject()

    async def _get_client(self, cache_name: str) -> AsyncRedis | None:
        """获取缓存客户端"""
        client = await self._cache_manager.get_async_client(cache_name)
        if client is None:
            logger.warning(f"【RedisSetOperations】获取缓存 '{cache_name}' 的客户端失败")
        return client

    async def sadd(self, key: str, *values: str, cache_name: str = "default") -> int:
        """添加元素到 Redis Set"""
        client = await self._get_client(cache_name)
        if not client:
            return 0

        try:
            return await client.sadd(key, *values)
        except RedisError:
            logger.error(f"【RedisSetOperations】SADD 失败 (键 '{key}')")
            return 0

    async def smembers(self, key: str, cache_name: str = "default") -> set[str]:
        """获取 Redis Set 的所有成员"""
        client = await self._get_client(cache_name)
        if not client:
            return set()

        try:
            members = await client.smembers(key)
            return {m.decode("utf-8") if isinstance(m, bytes) else m for m in members}
        except RedisError:
            logger.error(f"【RedisSetOperations】SMEMBERS 失败 (键 '{key}')")
            return set()

    async def srem(self, key: str, *values: str, cache_name: str = "default") -> int:
        """从 Redis Set 中移除元素"""
        client = await self._get_client(cache_name)
        if not client:
            return 0

        try:
            return await client.srem(key, *values)
        except RedisError:
            logger.error(f"【RedisSetOperations】SREM 失败 (键 '{key}')")
            return 0

    async def scard(self, key: str, cache_name: str = "default") -> int:
        """获取 Redis Set 的元素数量"""
        client = await self._get_client(cache_name)
        if not client:
            return 0

        try:
            return await client.scard(key)
        except RedisError:
            logger.error(f"【RedisSetOperations】SCARD 失败 (键 '{key}')")
            return 0

    async def sismember(self, key: str, value: str, cache_name: str = "default") -> Literal[0, 1] | bool:
        """检查元素是否在 Redis Set 中"""
        client = await self._get_client(cache_name)
        if not client:
            return False

        try:
            return await client.sismember(key, value)
        except RedisError:
            logger.error(f"【RedisSetOperations】SISMEMBER 失败 (键 '{key}')")
            return False

    async def delete_raw_key(self, key: str, cache_name: str = "default") -> int:
        """直接删除原始键（不经过 prefix 处理）"""
        client = await self._get_client(cache_name)
        if not client:
            return 0

        try:
            return await client.delete(key)
        except RedisError:
            logger.error(f"【RedisSetOperations】DELETE 失败 (键 '{key}')")
            return 0
