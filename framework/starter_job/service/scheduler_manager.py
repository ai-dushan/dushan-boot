"""
APScheduler 调度器管理器 — 管理调度器生命周期。

职责：初始化/启动/关闭 APScheduler 异步调度器
依赖：DatabaseConfigBuilder / JobConfigBuilder
被调用：JobStarter
"""

import asyncio
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from loguru import logger

from framework.starter_database.config.database_config_builder import DatabaseConfigBuilder
from framework.starter_di.decorators.components import framework
from framework.starter_job.config.job_config_builder import JobConfigBuilder

# 异步驱动 → 同步驱动映射
_ASYNC_DRIVER_PATTERN = re.compile(r"\+(?:aiosqlite|aiomysql|asyncpg)")


@framework
class SchedulerManager:
    """APScheduler 调度器管理器（单例）"""

    def __init__(self):
        self._scheduler: AsyncIOScheduler | None = None
        self._lock = asyncio.Lock()

    @staticmethod
    def _get_db_sync_url() -> str:
        """将异步数据库 URL 转为同步 URL（APScheduler 需要同步驱动）"""
        async_url = DatabaseConfigBuilder.get_database_url()
        if not async_url:
            return ""
        # sqlite+aiosqlite:///... → sqlite:///...
        # mysql+aiomysql://...   → mysql+pymysql://...
        # postgresql+asyncpg://  → postgresql://...
        sync_url = _ASYNC_DRIVER_PATTERN.sub("", async_url)
        if "mysql://" in sync_url and "+pymysql" not in sync_url:
            sync_url = sync_url.replace("mysql://", "mysql+pymysql://", 1)
        return sync_url

    async def get_scheduler(self) -> AsyncIOScheduler:
        """异步获取调度器单例"""
        if self._scheduler is None:
            async with self._lock:
                if self._scheduler is None:
                    logger.info("【SchedulerManager】初始化调度器...")
                    self._scheduler = await self._initialize()
        return self._scheduler

    async def _initialize(self) -> AsyncIOScheduler:
        """初始化调度器"""
        tz_value = JobConfigBuilder.get_settings().default_timezone
        tzinfo = None

        try:
            tzinfo = ZoneInfo(tz_value) if isinstance(tz_value, str) else tz_value
        except ZoneInfoNotFoundError:
            logger.error(f"【SchedulerManager】无法识别时区 '{tz_value}'，使用系统默认")

        db_sync_url = self._get_db_sync_url()
        options = JobConfigBuilder.build_scheduler_options(db_sync_url=db_sync_url, timezone=tzinfo or tz_value)

        logger.debug(f"【SchedulerManager】调度器配置: timezone={options['timezone']}")
        return AsyncIOScheduler(**options)

    async def start(self) -> None:
        """启动调度器"""
        scheduler = await self.get_scheduler()
        if not scheduler.running:
            scheduler.start()
            logger.info("【SchedulerManager】调度器已启动")
        else:
            logger.debug("【SchedulerManager】调度器已在运行")

    async def shutdown(self) -> None:
        """关闭调度器"""
        if self._scheduler and self._scheduler.running:
            self._scheduler.shutdown(wait=False)
            logger.info("【SchedulerManager】调度器已关闭")

    async def pre_destroy(self) -> None:
        """DI 容器生命周期钩子"""
        logger.info("【SchedulerManager】pre_destroy 钩子被调用")
        await self.shutdown()

    async def get_jobs(self) -> list:
        """获取所有任务"""
        scheduler = await self.get_scheduler()
        return scheduler.get_jobs()
