"""
会话提供者 — 管理数据库 Session 生命周期。

职责：初始化引擎 + 提供 Session 获取/释放
"""

from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from framework.starter_database.core.connection.connection_factory import ConnectionFactory
from framework.starter_database.core.session.session_pool import SessionPool
from framework.starter_database.core.transaction.transaction_manager import TransactionManager
from framework.starter_di.decorators.components import Inject, framework


@framework
class SessionProvider:
    """会话提供者"""

    _transaction_manager: TransactionManager = Inject()
    _connection_factory: ConnectionFactory = Inject()
    _session_pool: SessionPool = Inject()

    def __init__(self):
        self._engine: AsyncEngine | None = None
        self._session_factory = None
        self._initialized = False

    @property
    def engine(self) -> AsyncEngine | None:
        """获取引擎"""
        return self._engine

    def initialize(self, url: str, config) -> None:
        """初始化：创建引擎和 Session 工厂"""
        self._engine = self._connection_factory.create_engine(url, config)
        self._session_factory = self._connection_factory.create_session_factory(self._engine)
        self._session_pool.set_factories(self._session_factory, self._session_factory)
        self._initialized = True

    @asynccontextmanager
    async def transactional_session(self):
        """事务会话上下文"""
        async with self._transaction_manager.begin_transaction(self._session_factory) as session:
            yield session

    def get_session_context(self, readonly: bool = False) -> tuple[AsyncSession, bool]:
        """获取会话及所有权标记"""
        # 优先复用当前活动事务
        current = self._transaction_manager.get_current_session()
        if current:
            return current, False

        # 从 Session 池获取
        return self._session_pool.acquire(readonly=readonly), True

    async def shutdown(self) -> None:
        """关闭连接池"""
        await self._session_pool.close_all()
        if self._engine:
            await self._engine.dispose()
