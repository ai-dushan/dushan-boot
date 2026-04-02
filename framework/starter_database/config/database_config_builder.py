"""
数据库配置构建器 — 根据 db_type 自动生成连接 URL。

职责：统一配置获取入口，SQLite 时自动生成 URL
"""

from pathlib import Path

from loguru import logger

from framework.common.config.env_loader import EnvLoader
from framework.starter_database.config.database_settings import DatabaseSettings
from framework.starter_di.decorators.components import config_builder


@config_builder
class DatabaseConfigBuilder:
    """数据库配置构建器"""

    _settings: DatabaseSettings | None = None

    @classmethod
    def get_config(cls) -> DatabaseSettings:
        """获取数据库配置"""
        if cls._settings is None:
            cls._settings = EnvLoader.get_config(DatabaseSettings)
        return cls._settings

    @classmethod
    def get_database_url(cls, base_dir: Path | None = None) -> str:
        """获取数据库连接 URL（SQLite 自动生成）"""
        config = cls.get_config()

        # 如果显式指定了 URL，直接使用
        if config.url:
            return config.url

        # SQLite 自动生成
        if config.db_type == "sqlite":
            project_root = base_dir or Path.cwd()
            db_path = project_root / config.sqlite_path
            db_path.parent.mkdir(parents=True, exist_ok=True)
            url = f"sqlite+aiosqlite:///{db_path}"
            logger.debug(f"【DatabaseConfigBuilder】SQLite URL: {url}")
            return url

        # MySQL/PostgreSQL 必须配置 URL
        raise ValueError(f"db_type={config.db_type} 需要配置 DB_URL 环境变量")

    @classmethod
    def is_sqlite(cls) -> bool:
        """是否使用 SQLite"""
        return cls.get_config().db_type == "sqlite"
