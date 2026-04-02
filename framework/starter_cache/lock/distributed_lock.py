import asyncio
import uuid
from contextlib import asynccontextmanager

from loguru import logger
from redis.asyncio import Redis as AsyncRedis

from framework.starter_cache.enum.cache_name_enum import CacheNameEnum
from framework.starter_cache.exception.cache_error_code_constants import CacheErrorCodeConstants
from framework.starter_cache.exception.cache_exception import CacheLockError
from framework.starter_cache.provider.cache_client_provider import CacheClientProvider
from framework.starter_di.decorators.components import Inject, framework


@framework
class DistributedLock:
    """Redis 分布式锁实现"""

    _client_provider: CacheClientProvider = Inject()

    def __init__(self, lock_prefix: str = "lock"):
        self._lock_prefix = lock_prefix
        self._local_locks = {}

    def _get_lock_key(self, lock_name: str) -> str:
        """生成锁键名"""
        return f"{self._lock_prefix}:{lock_name}"

    async def _get_client(self, cache_name: str = CacheNameEnum.DEFAULT.code) -> AsyncRedis | None:
        """获取缓存客户端"""
        return await self._client_provider.get_async_client(cache_name, skip_init=True)

    async def _get_local_lock(self, lock_name: str) -> asyncio.Lock:
        """获取本地锁对象"""
        if lock_name not in self._local_locks:
            self._local_locks[lock_name] = asyncio.Lock()
        return self._local_locks[lock_name]

    async def acquire(
            self, lock_name: str, timeout: int = 10, wait_timeout: float = 1.0,
            cache_name: str = CacheNameEnum.DEFAULT.code
    ) -> str | None:
        """获取分布式锁"""
        local_lock = await self._get_local_lock(lock_name)

        try:
            local_acquired = await asyncio.wait_for(local_lock.acquire(), timeout=wait_timeout)
            if not local_acquired:
                return None
        except asyncio.TimeoutError:
            return None

        client = await self._get_client(cache_name)
        if not client:
            local_lock.release()
            return None

        lock_id = str(uuid.uuid4())
        lock_key = self._get_lock_key(lock_name)

        try:
            acquired = await client.set(lock_key, lock_id, nx=True, ex=timeout)
            if not acquired:
                local_lock.release()
                return None
            return lock_id
        except Exception:
            local_lock.release()
            logger.error(f"【DistributedLock】获取分布式锁 '{lock_name}' 失败")
            return None

    async def release(self, lock_name: str, lock_id: str, cache_name: str = CacheNameEnum.DEFAULT.code) -> bool:
        """释放分布式锁"""
        local_lock = await self._get_local_lock(lock_name)
        client = await self._get_client(cache_name)
        if not client:
            return False

        lock_key = self._get_lock_key(lock_name)

        try:
            script = """
            if redis.call("GET", KEYS[1]) == ARGV[1] then
                return redis.call("DEL", KEYS[1])
            else
                return 0
            end
            """
            result = await client.eval(script, 1, lock_key, lock_id)
            success = bool(result)

            try:
                local_lock.release()
            except RuntimeError:
                pass

            return success
        except Exception:
            logger.error(f"【DistributedLock】释放分布式锁 '{lock_name}' 失败")
            try:
                local_lock.release()
            except RuntimeError:
                pass
            return False

    @asynccontextmanager
    async def with_lock(
            self, lock_name: str, timeout: int = 10, wait_timeout: float = 1.0,
            cache_name: str = CacheNameEnum.DEFAULT.code
    ):
        """异步上下文管理器"""
        lock_id = await self.acquire(lock_name, timeout, wait_timeout, cache_name)
        try:
            if not lock_id:
                raise CacheLockError(
                    error_code=CacheErrorCodeConstants.CACHE_LOCK_ACQUIRE_FAILED,
                    msg=f"无法获取分布式锁 '{lock_name}'",
                )
            yield
        finally:
            if lock_id:
                await self.release(lock_name, lock_id, cache_name)
