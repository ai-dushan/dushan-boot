"""
缓存配置模型 — Redis standalone 连接参数。

职责：定义 REDIS_ 前缀的环境变量配置
依赖：pydantic-settings / config_decorator
被调用：CacheConfigBuilder
"""

from typing import ClassVar

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings


class CacheSettings(BaseSettings):
    """缓存基础配置模型（standalone 模式）"""

    DEFAULT_CACHE_DB_MAP: ClassVar[dict[str, int]] = {
        "default": 0,
        "custom": 1,
        "sessions": 2,
        "task_queue": 3,
        "server": 4,
        "test_cache": 5,
    }

    # 连接配置
    host: str = Field(default="127.0.0.1", description="Redis 主机地址")
    port: int = Field(default=6379, description="Redis 端口")
    username: str | None = Field(default=None, description="Redis 用户名")
    password: SecretStr | None = Field(default=None, description="Redis 密码")
    cache_db_map: dict[str, int] = Field(
        default_factory=lambda: CacheSettings.DEFAULT_CACHE_DB_MAP.copy(), description="缓存名称到 DB 索引的映射"
    )

    # 连接池配置
    max_connections: int = Field(default=50, description="最大连接数")
    socket_timeout: int = Field(default=5, description="Socket 超时时间（秒）")
    socket_connect_timeout: int = Field(default=5, description="Socket 连接超时时间（秒）")
    retry_on_timeout: bool = Field(default=True, description="超时是否自动重试")

    # 高级缓存功能配置
    enable_local_cache: bool = Field(default=True, description="是否启用本地缓存")
    local_cache_maxsize: int = Field(default=1000, description="本地缓存最大条目数")
    local_cache_default_ttl: int = Field(default=300, description="本地缓存默认过期时间（秒）")
    enable_cache_stats: bool = Field(default=True, description="是否启用缓存统计")

    # 缓存穿透防护
    enable_null_value_cache: bool = Field(default=True, description="是否启用空值缓存防止穿透")
    null_value_ttl: int = Field(default=60, description="空值缓存过期时间（秒）")

    model_config = {"env_prefix": "REDIS_"}
