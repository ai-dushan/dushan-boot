from loguru import logger
from redis import Redis
from redis.asyncio import Redis as AsyncRedis

from framework.starter_cache.enum.cache_name_enum import CacheNameEnum
from framework.starter_cache.exception.cache_exception import CacheConnectionError
from framework.starter_cache.manager.cache_manager import CacheManager
from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject


@framework
class CacheClientProvider:
    """缓存客户端提供者"""


    _cache_manager: CacheManager = Inject()

    async def get_async_client(
            self, cache_name: str = CacheNameEnum.SERVER.code, skip_init: bool = False
    ) -> AsyncRedis | None:
        """获取异步缓存客户端"""
        try:
            if skip_init and not self._cache_manager.is_initialized:
                return None
            return await self._cache_manager.get_async_client(cache_name)
        except CacheConnectionError:
            if not skip_init:
                raise
            return None
        except Exception:
            logger.error(f"【CacheClientProvider】获取异步客户端失败 (cache_name={cache_name})")
            return None

    def get_sync_client(self, cache_name: str = CacheNameEnum.SERVER.code, skip_init: bool = False) -> Redis | None:
        """获取同步缓存客户端"""
        try:
            if skip_init and not self._cache_manager.is_initialized:
                return None
            return self._cache_manager.get_sync_client(cache_name)
        except CacheConnectionError:
            if not skip_init:
                raise
            return None
        except Exception:
            logger.error(f"【CacheClientProvider】获取同步客户端失败 (cache_name={cache_name})")
            return None

    async def get_default_async_client(self, skip_init: bool = False) -> AsyncRedis | None:
        """获取默认异步客户端"""
        return await self.get_async_client(CacheNameEnum.DEFAULT.code, skip_init)

    def get_default_sync_client(self, skip_init: bool = False) -> Redis | None:
        """获取默认同步客户端"""
        return self.get_sync_client(CacheNameEnum.DEFAULT.code, skip_init)

    async def get_server_async_client(self) -> AsyncRedis | None:
        """获取服务器异步客户端"""
        return await self.get_async_client(CacheNameEnum.SERVER.code)

    def get_server_sync_client(self) -> Redis | None:
        """获取服务器同步客户端"""
        return self.get_sync_client(CacheNameEnum.SERVER.code)

    async def get_sessions_async_client(self) -> AsyncRedis | None:
        """获取会话异步客户端"""
        return await self.get_async_client(CacheNameEnum.SESSIONS.code)

    def get_sessions_sync_client(self) -> Redis | None:
        """获取会话同步客户端"""
        return self.get_sync_client(CacheNameEnum.SESSIONS.code)
