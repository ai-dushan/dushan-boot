"""
缓存配置构建器 — 从 CacheSettings 生成 Redis 连接配置。

职责：读取环境配置 → 构建 standalone 模式的 Redis URL 和连接参数
依赖：CacheSettings / EnvLoader
被调用：CacheStarter
"""

from typing import Any

from loguru import logger

from framework.starter_cache.config.cache_settings import CacheSettings
from framework.common.config.env_loader import EnvLoader
from framework.starter_di.decorators.components import config_builder


@config_builder
class CacheConfigBuilder:
    """缓存配置构建器（standalone 模式）"""

    @staticmethod
    def _get_settings() -> CacheSettings:
        """获取配置实例"""
        return EnvLoader.get_config(CacheSettings)

    @classmethod
    def get_cache_configurations(cls) -> dict[str, dict[str, Any]]:
        """生成所有缓存的连接配置"""
        settings = cls._get_settings()
        logger.info("【CacheConfigBuilder】Redis 连接模式: standalone")
        return cls._build_standalone_configs(settings)

    @classmethod
    def _build_standalone_configs(cls, settings: CacheSettings) -> dict[str, dict[str, Any]]:
        """构建 standalone 模式配置"""
        configurations: dict[str, dict[str, Any]] = {}
        password = settings.password.get_secret_value() if settings.password else None
        username = settings.username

        for cache_name, db_index in settings.cache_db_map.items():
            url = cls._build_redis_url(
                host=settings.host,
                port=settings.port,
                db=db_index,
                username=username,
                password=password,
            )
            configurations[cache_name] = {
                "url": url,
                "options": cls._build_common_options(settings),
            }

        return configurations

    # ── 工具方法 ──────────────────────────────────────────

    @classmethod
    def get_local_cache_maxsize(cls) -> int:
        """获取本地缓存最大条目数"""
        return cls._get_settings().local_cache_maxsize

    @classmethod
    def get_local_cache_default_ttl(cls) -> int:
        """获取本地缓存默认过期时间"""
        return cls._get_settings().local_cache_default_ttl

    @classmethod
    def is_local_cache_enabled(cls) -> bool:
        """检查是否启用本地缓存"""
        return cls._get_settings().enable_local_cache

    @classmethod
    def is_null_value_cache_enabled(cls) -> bool:
        """检查是否启用空值缓存防穿透"""
        return cls._get_settings().enable_null_value_cache

    @classmethod
    def get_null_value_ttl(cls) -> int:
        """获取空值缓存 TTL"""
        return cls._get_settings().null_value_ttl

    @staticmethod
    def _build_redis_url(
            host: str,
            port: int,
            db: int,
            username: str | None = None,
            password: str | None = None,
    ) -> str:
        """构建 Redis URL"""
        if username and password:
            return f"redis://{username}:{password}@{host}:{port}/{db}"
        elif password:
            return f"redis://:{password}@{host}:{port}/{db}"
        else:
            return f"redis://{host}:{port}/{db}"

    @staticmethod
    def _build_common_options(settings: CacheSettings) -> dict[str, Any]:
        """构建公共连接选项"""
        return {
            "socket_timeout": settings.socket_timeout,
            "socket_connect_timeout": settings.socket_connect_timeout,
            "decode_responses": True,
            "max_connections": settings.max_connections,
            "retry_on_timeout": settings.retry_on_timeout,
        }
