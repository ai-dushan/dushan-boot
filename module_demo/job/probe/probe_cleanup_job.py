"""
探针清理定时任务
==============
Role: 定期清理过期探针数据
Deps: JobHandler
Called-by: 定时任务调度器
"""

from typing import Any

from loguru import logger

from framework.starter_job.decorator.job_decorator import job
from framework.starter_job.handler.job_handler import JobHandler


@job(name="probeCleanupJob")
class ProbeCleanupJob(JobHandler):
    """探针数据清理任务"""

    async def execute(
        self, param: str | None, context: dict[str, Any] | None = None
    ) -> Any:
        """执行清理逻辑"""
        logger.info("【ProbeCleanupJob】开始执行探针数据清理任务")
        # 实际场景：清理超过 7 天的历史探针记录
        logger.info("【ProbeCleanupJob】探针数据清理任务完成")
        return "探针数据清理完成"

    async def pre_execute(self, context: dict[str, Any]) -> bool:
        """前置检查"""
        logger.info("【ProbeCleanupJob】前置检查通过")
        return True
