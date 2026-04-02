"""
连接工厂 — 创建 SQLAlchemy 异步引擎和会话工厂。

职责：根据 URL 创建引擎（自动适配 SQLite/MySQL/PostgreSQL）
"""

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from framework.starter_database.config.database_settings import DatabaseSettings
from framework.starter_di.decorators.components import framework


@framework
class ConnectionFactory:
    """连接工厂"""

    @staticmethod
    def create_engine(url: str, config: DatabaseSettings) -> AsyncEngine:
        """创建异步引擎（SQLite 不使用连接池参数）"""
        is_sqlite = url.startswith("sqlite")

        kwargs = {"url": url, "echo": config.echo}

        if not is_sqlite:
            kwargs.update(
                pool_size=config.pool_size,
                max_overflow=config.max_overflow,
                pool_timeout=config.pool_timeout,
                pool_recycle=config.pool_recycle,
                pool_pre_ping=True,
            )

        return create_async_engine(**kwargs)

    @staticmethod
    def create_session_factory(engine: AsyncEngine) -> async_sessionmaker:
        """创建 Session 工厂"""
        return async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
