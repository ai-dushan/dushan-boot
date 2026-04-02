"""
数据库启动器 — 初始化数据库引擎。

职责：读取配置 → 创建引擎 → 初始化模型监听器 → 注册状态
"""

from pathlib import Path

from loguru import logger

from framework.starter_database.config.database_config_builder import DatabaseConfigBuilder
from framework.starter_database.core.model.event_listener import ModelEventListener
from framework.starter_database.core.session.provider import SessionProvider
from framework.starter_database.core.soft_delete.soft_delete_filter import SoftDeleteFilter
from framework.starter_database.state.database_state_keys import (
    DATABASE_MANAGER_KEY,
    SESSION_PROVIDER_KEY,
)
from framework.starter_di.core.state.state_manager import StateManager
from framework.starter_di.decorators.components import Inject, framework


@framework
class DatabaseStarter:
    """数据库启动器"""

    _state_manager: StateManager = Inject()
    _session_provider: SessionProvider = Inject()

    _model_listener: ModelEventListener = Inject()
    _soft_delete_filter: SoftDeleteFilter = Inject()

    def __init__(self):
        self._initialized = False

    async def initialize(self, base_dir: Path | None = None) -> None:
        """初始化数据库"""
        if self._initialized:
            return

        logger.info("【DatabaseStarter】初始化数据库...")



        config = DatabaseConfigBuilder.get_config()
        url = DatabaseConfigBuilder.get_database_url(base_dir)

        self._session_provider.initialize(url=url, config=config)
        self._model_listener.init_listeners()
        self._soft_delete_filter.init_filter()

        # 注册到全局状态
        self._state_manager.register_state(SESSION_PROVIDER_KEY, self._session_provider)

        self._state_manager.register_state(DATABASE_MANAGER_KEY, self._session_provider)

        self._initialized = True

        db_type = config.db_type
        logger.info(f"【DatabaseStarter】数据库初始化完成 (type={db_type})")

    async def shutdown(self) -> None:
        """关闭数据库连接"""
        logger.info("【DatabaseStarter】关闭连接池...")
        await self._session_provider.shutdown()
        logger.info("【DatabaseStarter】连接池已关闭")
