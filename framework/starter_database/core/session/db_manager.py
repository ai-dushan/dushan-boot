"""
数据库管理器 — Session 获取的便捷入口。

职责：封装 SessionProvider，提供读写 Session 接口
"""

from sqlalchemy.ext.asyncio import AsyncSession

from framework.starter_database.core.session.provider import SessionProvider
from framework.starter_di.decorators.components import Inject, framework


@framework
class DatabaseManager:
    """数据库管理器"""

    _provider: SessionProvider = Inject()

    @property
    def engine(self):
        return self._provider.engine

    def get_session(self, readonly: bool = False) -> tuple[AsyncSession, bool]:
        """获取会话"""
        return self._provider.get_session_context(readonly=readonly)
