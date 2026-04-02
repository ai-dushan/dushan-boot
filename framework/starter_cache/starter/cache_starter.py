from loguru import logger

from framework.starter_cache.config.cache_config_builder import CacheConfigBuilder
from framework.starter_cache.enum.cache_name_enum import CacheNameEnum
from framework.starter_cache.handler.cache_handler import CacheHandler
from framework.starter_cache.manager.cache_manager import CacheManager
from framework.starter_cache.registry.cache_key_registrar import CacheKeyRegistrar
from framework.starter_cache.state.cache_state_keys import CACHE_CLIENT_KEY, CACHE_SYNC_CLIENT_KEY
from framework.starter_di.core.state.state_manager import get_state_manager
from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject


@framework
class CacheStarter:
    """缓存系统启动器"""

    _cache_manager: CacheManager = Inject()
    _cache_handler: CacheHandler = Inject()
    _cache_key_registrar: CacheKeyRegistrar = Inject()

    async def initialize(self):
        """初始化缓存系统"""
        if self._cache_manager.is_initialized:
            logger.info("【CacheStarter】缓存系统已初始化")
            return

        try:
            logger.info("【CacheStarter】开始初始化缓存系统...")

            self._cache_key_registrar.register_all()
            logger.info("【CacheStarter】缓存键常量注册完成")

            cache_configurations = CacheConfigBuilder.get_cache_configurations()
            await self._cache_manager.initialize(cache_configurations)
            logger.info("【CacheStarter】缓存管理器初始化完成")

            # 配置空值缓存防穿透
            if CacheConfigBuilder.is_null_value_cache_enabled():
                null_ttl = CacheConfigBuilder.get_null_value_ttl()
                self._cache_handler.configure_null_value_cache(enabled=True, ttl=null_ttl)

            state_manager = get_state_manager()
            if state_manager is None:
                logger.warning("【CacheStarter】状态管理器未初始化")
            else:
                server_async_client = await self._cache_manager.get_async_client(CacheNameEnum.SERVER.code)
                if server_async_client:
                    state_manager.register_state(CACHE_CLIENT_KEY, server_async_client)
                    logger.info("【CacheStarter】异步缓存客户端已注册到状态管理器")

                server_sync_client = self._cache_manager.get_sync_client(CacheNameEnum.SERVER.code)
                if server_sync_client:
                    state_manager.register_state(CACHE_SYNC_CLIENT_KEY, server_sync_client)
                    logger.info("【CacheStarter】同步缓存客户端已注册到状态管理器")

            logger.info("【CacheStarter】缓存系统初始化完成")
        except Exception:
            logger.error("【CacheStarter】缓存系统初始化失败")
            raise

    async def shutdown(self):
        """关闭缓存系统"""
        try:
            logger.info("【CacheStarter】开始关闭缓存系统...")
            await self._cache_manager.close_connections()
            logger.info("【CacheStarter】缓存系统关闭完成")
        except Exception:
            logger.error("【CacheStarter】缓存系统关闭失败")
