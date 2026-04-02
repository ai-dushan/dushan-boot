import asyncio
from collections import OrderedDict
from collections.abc import Awaitable, Callable
from datetime import timedelta
from typing import Any

from loguru import logger

from framework.common.utils.date.date_utils import DateUtils
from framework.starter_cache.config.cache_config_builder import CacheConfigBuilder
from framework.starter_cache.exception.cache_exception import CacheOperationError
from framework.starter_cache.handler.cache_handler import CacheHandler
from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject

_date_utils = DateUtils()


class LocalCacheEntry:
    """本地缓存条目"""

    __slots__ = ("value", "created_at", "ttl", "access_count")

    def __init__(self, value: Any, ttl: int | None = None):
        self.value = value
        self.created_at = _date_utils.now()
        self.ttl = ttl
        self.access_count = 0

    def is_expired(self) -> bool:
        """检查是否过期"""
        if self.ttl is None:
            return False
        return _date_utils.now() - self.created_at > timedelta(seconds=self.ttl)

    def access(self):
        """记录访问"""
        self.access_count += 1


@framework
class LocalCache:
    """本地缓存实现（LRU + TTL）"""

    _cache_handler: CacheHandler = Inject()

    def __init__(self):
        """从配置中初始化"""
        self._cache: OrderedDict[str, LocalCacheEntry] = OrderedDict()
        self._maxsize = CacheConfigBuilder.get_local_cache_maxsize()
        self._default_ttl = CacheConfigBuilder.get_local_cache_default_ttl()
        self._lock = asyncio.Lock()

        # 统计信息
        self._hits = 0
        self._misses = 0
        self._evictions = 0
        self._expirations = 0

        self._cleanup_task: asyncio.Task | None = None
        self._cleanup_interval = 60

        logger.info(f"【LocalCache】本地缓存初始化: maxsize={self._maxsize}, default_ttl={self._default_ttl}s")

    async def start_cleanup_task(self):
        """启动自动清理任务"""
        if self._cleanup_task is None or self._cleanup_task.done():
            self._cleanup_task = asyncio.create_task(self._auto_cleanup())
            logger.info("【LocalCache】本地缓存自动清理任务已启动")

    async def stop_cleanup_task(self):
        """停止自动清理任务"""
        if self._cleanup_task and not self._cleanup_task.done():
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass
            logger.info("【LocalCache】本地缓存自动清理任务已停止")

    async def _auto_cleanup(self):
        """自动清理过期条目"""
        while True:
            try:
                await asyncio.sleep(self._cleanup_interval)
                await self.cleanup_expired()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"【LocalCache】自动清理过期条目失败: {e}")

    async def cleanup_expired(self) -> int:
        """清理所有过期条目"""
        async with self._lock:
            expired_keys = [key for key, entry in self._cache.items() if entry.is_expired()]

            for key in expired_keys:
                del self._cache[key]
                self._expirations += 1

            if expired_keys:
                logger.debug(f"【LocalCache】清理了 {len(expired_keys)} 个过期缓存条目")

            return len(expired_keys)

    async def get(self, key: str) -> Any | None:
        """获取缓存值"""
        async with self._lock:
            if key not in self._cache:
                self._misses += 1
                return None

            entry = self._cache[key]

            # 检查是否过期
            if entry.is_expired():
                del self._cache[key]
                self._misses += 1
                self._expirations += 1
                return None

            # 移到末尾（LRU）
            self._cache.move_to_end(key)
            entry.access()
            self._hits += 1
            return entry.value

    async def set(self, key: str, value: Any, ttl: int | None = None) -> bool:
        """设置缓存值"""
        async with self._lock:
            # 检查是否需要淘汰
            if key not in self._cache and len(self._cache) >= self._maxsize:
                # 淘汰最旧的条目（LRU）
                evicted_key, _ = self._cache.popitem(last=False)
                self._evictions += 1
                logger.debug(f"【LocalCache】淘汰缓存条目: {evicted_key}")

            # 设置缓存
            entry_ttl = ttl if ttl is not None else self._default_ttl
            self._cache[key] = LocalCacheEntry(value, entry_ttl)
            self._cache.move_to_end(key)
            return True

    async def delete(self, key: str) -> bool:
        """删除缓存值"""
        async with self._lock:
            if key in self._cache:
                del self._cache[key]
                return True
            return False

    async def clear(self) -> None:
        """清空缓存"""
        async with self._lock:
            self._cache.clear()
            logger.info("【LocalCache】本地缓存已清空")

    def get_stats(self) -> dict[str, Any]:
        """获取缓存统计"""
        total = self._hits + self._misses
        hit_rate = self._hits / total if total > 0 else 0

        return {
            "hits": self._hits,
            "misses": self._misses,
            "total_requests": total,
            "hit_rate": hit_rate,
            "evictions": self._evictions,
            "expirations": self._expirations,
            "current_size": len(self._cache),
            "max_size": self._maxsize,
            "memory_usage_percent": len(self._cache) / self._maxsize * 100 if self._maxsize > 0 else 0,
        }

    def reset_stats(self):
        """重置统计信息"""
        self._hits = 0
        self._misses = 0
        self._evictions = 0
        self._expirations = 0

    async def get_or_set(
            self, key: str, loader: Callable[[], Awaitable[Any]], ttl: int | None = None, use_remote: bool = True
    ) -> Any:
        """获取或设置缓存（支持本地 + 远程）"""
        value = await self.get(key)
        if value is not None:
            return value

        # 尝试远程缓存
        if use_remote:
            try:
                # 解析键，提取 prefix 和 identifier
                parts = key.split(":", 1)
                if len(parts) == 2:
                    prefix, identifier = parts
                    remote_value = await self._cache_handler.get_value(
                        prefix=prefix, identifier=identifier, cache_name="default", tenant_aware=False
                    )
                    if remote_value is not None:
                        # 同步到本地缓存
                        await self.set(key, remote_value, ttl)
                        return remote_value
            except CacheOperationError as e:
                logger.warning(f"【LocalCache】从远程缓存获取失败: {e}")
            except Exception as e:
                logger.warning(f"【LocalCache】获取远程缓存时发生未知错误: {e}")

        # 加载数据
        loaded_value = await loader()

        # 同时设置本地和远程缓存
        await self.set(key, loaded_value, ttl)

        if use_remote:
            try:
                parts = key.split(":", 1)
                if len(parts) == 2:
                    prefix, identifier = parts
                    await self._cache_handler.set_value(
                        prefix=prefix,
                        identifier=identifier,
                        value=loaded_value,
                        timeout=ttl,
                        cache_name="default",
                        tenant_aware=False,
                    )
            except CacheOperationError as e:
                logger.warning(f"【LocalCache】设置远程缓存失败: {e}")
            except Exception as e:
                logger.warning(f"【LocalCache】设置远程缓存时发生未知错误: {e}")

        return loaded_value

    async def mget(self, keys: list[str]) -> dict[str, Any]:
        """批量获取缓存值"""
        result = {}
        async with self._lock:
            for key in keys:
                if key in self._cache:
                    entry = self._cache[key]
                    if not entry.is_expired():
                        result[key] = entry.value
                        entry.access()
                        self._hits += 1
                    else:
                        del self._cache[key]
                        self._misses += 1
                        self._expirations += 1
                else:
                    self._misses += 1

        return result

    async def mset(self, items: dict[str, Any], ttl: int | None = None) -> int:
        """批量设置缓存值"""
        count = 0
        for key, value in items.items():
            if await self.set(key, value, ttl):
                count += 1
        return count
