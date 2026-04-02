import asyncio
from collections import deque

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from framework.starter_di.decorators.components import framework

_DEFAULT_POOL_SIZE = 20
_IDLE_TIMEOUT = 300


@framework
class SessionPool:
    """Session 复用池"""

    def __init__(self):
        self._write_pool: deque = deque()
        self._read_pool: deque = deque()
        self._write_factory: async_sessionmaker | None = None
        self._read_factory: async_sessionmaker | None = None
        self._max_size = _DEFAULT_POOL_SIZE
        self._lock = asyncio.Lock()

    def set_factories(
            self, write_factory: async_sessionmaker, read_factory: async_sessionmaker,
            max_size: int = _DEFAULT_POOL_SIZE
    ):
        """设置 Session 工厂"""
        self._write_factory = write_factory
        self._read_factory = read_factory
        self._max_size = max_size

    def acquire(self, readonly: bool = False) -> AsyncSession:
        """获取 Session（优先复用池中的）"""
        pool = self._read_pool if readonly else self._write_pool
        factory = self._read_factory if readonly else self._write_factory

        if pool:
            return pool.popleft()

        return factory()

    async def release(self, session: AsyncSession, readonly: bool = False):
        """归还 Session 到池中"""
        pool = self._read_pool if readonly else self._write_pool

        if len(pool) < self._max_size:
            session.expunge_all()
            await session.rollback()
            pool.append(session)
        else:
            await session.close()

    async def close_all(self):
        """关闭所有池中的 Session"""
        async with self._lock:
            for session in self._write_pool:
                await session.close()
            for session in self._read_pool:
                await session.close()
            self._write_pool.clear()
            self._read_pool.clear()

    def get_stats(self) -> dict:
        """获取池统计信息"""
        return {
            "write_pool_size": len(self._write_pool),
            "read_pool_size": len(self._read_pool),
            "max_size": self._max_size,
        }
