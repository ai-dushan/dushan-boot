from collections.abc import Awaitable, Callable
from typing import TypeVar

from loguru import logger

from framework.starter_cache.enum.cache_name_enum import CacheNameEnum
from framework.starter_cache.handler.cache_handler import CacheHandler
from framework.starter_cache.lock.distributed_lock import DistributedLock
from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject

K = TypeVar("K")
V = TypeVar("V")


@framework
class CacheUtils:
    """缓存工具类"""

    _cache_handler: CacheHandler = Inject()
    _distributed_lock: DistributedLock = Inject()

    async def build_async_reloading_cache(
            self,
            prefix: str,
            ttl: int,
            loader: Callable[[K], Awaitable[V]],
            cache_name: str = CacheNameEnum.DEFAULT.code,
            tenant_aware: bool = False,
            use_distributed_lock: bool = True,
    ) -> Callable[[K], Awaitable[V | None]]:
        """构建异步刷新缓存"""

        async def get_from_cache_or_load(key: K) -> V | None:
            identifier = str(key)

            cached_value = await self._cache_handler.get_value(
                prefix=prefix, identifier=identifier, cache_name=cache_name, tenant_aware=tenant_aware
            )

            if cached_value is not None:
                return cached_value

            if use_distributed_lock:
                lock_name = f"cache_lock:{prefix}:{identifier}"
                try:
                    async with self._distributed_lock.with_lock(lock_name, timeout=30, wait_timeout=0.5):
                        cached_value = await self._cache_handler.get_value(
                            prefix=prefix, identifier=identifier, cache_name=cache_name, tenant_aware=tenant_aware
                        )
                        if cached_value is not None:
                            return cached_value

                        loaded_value = await loader(key)
                        if loaded_value is not None:
                            await self._cache_handler.set_value(
                                prefix=prefix,
                                identifier=identifier,
                                value=loaded_value,
                                timeout=ttl,
                                cache_name=cache_name,
                                tenant_aware=tenant_aware,
                            )
                        return loaded_value
                except RuntimeError:
                    logger.warning(f"【CacheUtils】获取缓存锁失败: {prefix}:{identifier}")

            try:
                loaded_value = await loader(key)
                if loaded_value is not None:
                    await self._cache_handler.set_value(
                        prefix=prefix,
                        identifier=identifier,
                        value=loaded_value,
                        timeout=ttl,
                        cache_name=cache_name,
                        tenant_aware=tenant_aware,
                    )
                return loaded_value
            except Exception:
                logger.error(f"【CacheUtils】执行加载函数失败 (键 '{prefix}:{identifier}')")
                return None

        return get_from_cache_or_load

    async def delete(
            self, prefix: str, key: str, cache_name: str = CacheNameEnum.DEFAULT.code, tenant_aware: bool = False
    ) -> int:
        """删除指定缓存键"""
        return await self._cache_handler.delete_key(
            prefix=prefix, identifier=key, cache_name=cache_name, tenant_aware=tenant_aware
        )

    async def batch_delete(
            self,
            prefix: str,
            keys: list | None = None,
            fuzzy: bool = False,
            cache_name: str = CacheNameEnum.DEFAULT.code,
            tenant_aware: bool = False,
    ) -> int:
        """批量删除缓存键"""
        return await self._cache_handler.batch_delete(
            prefix=prefix, identifiers=keys, fuzzy=fuzzy, cache_name=cache_name, tenant_aware=tenant_aware
        )

    async def refresh_cache(
            self,
            prefix: str,
            key: K,
            loader: Callable[[K], Awaitable[V]],
            ttl: int,
            cache_name: str = CacheNameEnum.DEFAULT.code,
            tenant_aware: bool = False,
    ) -> V | None:
        """刷新缓存"""
        try:
            loaded_value = await loader(key)
            if loaded_value is not None:
                identifier = str(key)
                await self._cache_handler.set_value(
                    prefix=prefix,
                    identifier=identifier,
                    value=loaded_value,
                    timeout=ttl,
                    cache_name=cache_name,
                    tenant_aware=tenant_aware,
                )
            return loaded_value
        except Exception:
            logger.error(f"【CacheUtils】刷新缓存失败 (键 '{prefix}:{key}')")
            return None
