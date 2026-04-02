from typing import Any

from apscheduler.executors.asyncio import AsyncIOExecutor
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore

from framework.common.config.env_loader import EnvLoader
from framework.starter_di.decorators.components import config_builder
from framework.starter_job.config.job_settings import JobSettings


@config_builder
class JobConfigBuilder:
    """APScheduler 配置构建器"""

    @classmethod
    def get_settings(cls) -> JobSettings:
        """获取任务配置实例"""
        return EnvLoader.get_config(JobSettings)

    @classmethod
    def get_job_stores(cls, db_sync_url: str) -> dict[str, Any]:
        """构建 Job Stores 配置"""
        config = cls.get_settings()
        return {"default": SQLAlchemyJobStore(url=db_sync_url, tablename=config.job_store_table_name)}

    @classmethod
    def get_executors(cls) -> dict[str, Any]:
        """构建 Executors 配置"""
        return {"default": AsyncIOExecutor()}

    @classmethod
    def get_job_defaults(cls) -> dict[str, Any]:
        """构建 Job Defaults 配置"""
        config = cls.get_settings()
        return {
            "coalesce": config.job_defaults_coalesce,
            "max_instances": config.job_defaults_max_instances,
            "misfire_grace_time": config.job_defaults_misfire_grace_time,
        }

    @classmethod
    def build_scheduler_options(cls, db_sync_url: str, timezone: str) -> dict[str, Any]:
        """构建 APScheduler 的核心配置选项字典"""
        return {
            "jobstores": cls.get_job_stores(db_sync_url),
            "executors": cls.get_executors(),
            "job_defaults": cls.get_job_defaults(),
            "timezone": timezone,
        }
