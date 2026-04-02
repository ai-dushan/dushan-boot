from contextlib import asynccontextmanager
from contextvars import ContextVar

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from framework.starter_database.exception.database_error_code_constants import DatabaseErrorCodeConstants
from framework.starter_database.exception.database_exception import DatabaseSessionException
from framework.starter_di.decorators.components import framework


@framework
class TransactionManager:
    """事务管理器"""

    _current_session: ContextVar[AsyncSession | None] = ContextVar("_current_session", default=None)

    @asynccontextmanager
    async def begin_transaction(self, session_factory: async_sessionmaker):
        """开始新事务"""
        if self.is_transaction_active():
            yield self.get_current_session()
            return

        session = session_factory()
        token = self._current_session.set(session)
        try:
            async with session.begin():
                yield session
        finally:
            await session.close()
            self._current_session.reset(token)

    def is_transaction_active(self) -> bool:
        return self._current_session.get() is not None

    def get_current_session(self) -> AsyncSession | None:
        return self._current_session.get()

    def require_transaction(self) -> AsyncSession:
        """强制要求事务存在"""
        session = self.get_current_session()
        if not session:
            raise DatabaseSessionException(
                error_code=DatabaseErrorCodeConstants.DATABASE_NO_ACTIVE_TRANSACTION,
            )
        return session
