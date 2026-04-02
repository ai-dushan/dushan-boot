from typing import ClassVar

from loguru import logger

from framework.starter_cache.model.cache_key_model import CacheKey


class CacheKeyRegistry:
    """缓存键注册表"""

    _all_constants_dict: ClassVar[dict[str, CacheKey]] = {}
    _initialized: ClassVar[bool] = False

    @classmethod
    def init(cls):
        """初始化注册表"""
        if cls._initialized:
            logger.debug("【CacheKeyRegistry】注册表已初始化，进行重置")

        cls._all_constants_dict.clear()
        cls._initialized = True
        logger.info("【CacheKeyRegistry】注册表初始化完成")

    @classmethod
    def register(cls, cache_key: CacheKey):
        """注册一个 CacheKey 实例"""
        if not cls._initialized:
            cls.init()

        if cache_key.key in cls._all_constants_dict:
            logger.debug(f"【CacheKeyRegistry】发现重复的键: '{cache_key.key}'")

        cls._all_constants_dict[cache_key.key] = cache_key

    @classmethod
    def get_all_keys(cls) -> list[str]:
        """获取所有已加载的缓存键名列表"""
        if not cls._initialized:
            return []
        return list(cls._all_constants_dict.keys())

    @classmethod
    def get_all_constants(cls) -> dict[str, CacheKey]:
        """获取所有已加载的缓存键常量字典"""
        if not cls._initialized:
            return {}
        return cls._all_constants_dict.copy()

    @classmethod
    def get_tenant_aware_keys(cls) -> list[str]:
        """获取所有需要租户隔离的缓存键名列表"""
        if not cls._initialized:
            return []
        return [key.key for key in cls._all_constants_dict.values() if key.tenant_aware]

    @classmethod
    def get_constant_by_key(cls, key: str) -> CacheKey | None:
        """根据键名获取缓存键常量"""
        if not cls._initialized:
            return None
        return cls._all_constants_dict.get(key)

    @classmethod
    def is_tenant_aware(cls, key: str) -> bool:
        """检查指定键是否需要租户隔离"""
        if not cls._initialized:
            return False
        const = cls.get_constant_by_key(key)
        return const.tenant_aware if const else False

    @classmethod
    def get_formatted_key(cls, key: str, *args) -> str:
        """获取格式化后的键"""
        if not cls._initialized:
            return key
        if args:
            return f"{key}:" + ":".join(map(str, args))
        return key
