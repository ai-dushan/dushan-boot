import inspect

from loguru import logger

from framework.starter_cache.model.cache_key_model import CacheKey
from framework.starter_cache.registry.cache_key_registry import CacheKeyRegistry
from framework.starter_di.decorators.components import framework
from framework.starter_scanner.core.scanner_registry import ScannerRegistry


@framework
class CacheKeyRegistrar:
    """自动发现并注册所有 CacheKey 实例"""

    def register_all(self):
        """使用 ScannerRegistry 自动发现并注册"""
        logger.info("【CacheKeyRegistrar】开始自动注册 CacheKey 实例...")

        CacheKeyRegistry.init()

        key_container_classes = ScannerRegistry.get_components(component_type="cache_key_container")

        if not key_container_classes:
            logger.warning("【CacheKeyRegistrar】未发现任何 'cache_key_container' 组件")
            return

        registered_containers = 0
        total_keys_registered = 0

        for container_class in key_container_classes:
            try:
                keys_in_container = 0
                for _, member in inspect.getmembers(container_class):
                    if isinstance(member, CacheKey):
                        CacheKeyRegistry.register(member)
                        keys_in_container += 1

                if keys_in_container > 0:
                    registered_containers += 1
                    total_keys_registered += keys_in_container
                    logger.debug(f"【CacheKeyRegistrar】已处理容器 '{container_class.__name__}'")
            except Exception:
                logger.error(f"【CacheKeyRegistrar】处理容器 '{container_class.__name__}' 时出错")

        total_keys = len(CacheKeyRegistry.get_all_keys())
        logger.info(f"【CacheKeyRegistrar】注册完成，共 {registered_containers} 个容器，{total_keys} 个键")
