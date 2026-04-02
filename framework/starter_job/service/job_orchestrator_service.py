"""
任务编排器 — 任务完整生命周期管理。

职责：获取任务 → 匹配处理器 → 执行（含重试） → 更新状态
依赖：JobInvokerService / JobHandlerRegistry / JobServiceProvider
被调用：orchestrated_job_entry
"""

import asyncio

from loguru import logger

from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject
from framework.starter_job.enum.job_execution_status import JobExecutionStatus
from framework.starter_job.enum.job_status_enum import JobStatusEnum
from framework.starter_job.handler.job_handler_registry import JobHandlerRegistry
from framework.starter_job.service.job_invoker_service import JobInvokerService
from framework.starter_job.spi.job_service_provider import JobServiceProvider
from framework.starter_job.strategy.retry_policy import RetryPolicy


@framework
class JobOrchestratorService:
    """任务编排器，负责任务完整生命周期（获取任务、处理重试、更新状态）"""

    _job_service: JobServiceProvider = Inject()
    _job_invoker_service: JobInvokerService = Inject()
    _job_handler_registry: JobHandlerRegistry = Inject()

    async def orchestrate(self, job_id: int, handler_name: str, handler_param: str | None) -> None:
        """编排并执行一个完整的任务"""
        try:
            job = await self._job_service.get_job(job_id)
            if not job:
                logger.info(f"【JobOrchestrator】任务未找到: JobID={job_id}")
                return

            if job.handler_name != handler_name:
                logger.info(
                    f"【JobOrchestrator】处理器不匹配: JobID={job_id}, 参数={handler_name}, 数据库={job.handler_name}"
                )

            handler = self._job_handler_registry.get(job.handler_name)
            if not handler:
                logger.info(f"【JobOrchestrator】处理器未注册: {job.handler_name}")
                return

        except Exception as e:
            logger.error(f"【JobOrchestrator】准备任务失败: JobID={job_id}, {type(e).__name__} - {e}")
            return

        handler_policy = handler.get_retry_policy() or {}
        handler_max = int(handler_policy.get("max_retries", job.retry_count or 0) or 0)
        handler_interval = int(handler_policy.get("retry_interval", job.retry_interval or 0) or 0)
        retry_policy = RetryPolicy(handler_max, handler_interval)
        last_exception = None

        for attempt in range(1, retry_policy.total_attempts() + 1):
            status, result = await self._job_invoker_service.invoke(job, handler, attempt)

            if status == JobExecutionStatus.SUCCESS:
                logger.info(f"【JobOrchestrator】任务成功: JobID={job.id}")
                return

            if status == JobExecutionStatus.SKIPPED:
                logger.info(f"【JobOrchestrator】任务跳过: JobID={job.id}")
                return

            last_exception = result
            if retry_policy.has_more_retries(attempt):
                wait_seconds = retry_policy.get_wait_seconds()
                if wait_seconds > 0:
                    logger.info(
                        f"【JobOrchestrator】{wait_seconds:.2f}秒后重试: "
                        f"JobID={job.id}, 下次={attempt + 1}/{retry_policy.total_attempts()}"
                    )
                    await asyncio.sleep(wait_seconds)
            else:
                logger.info(f"【JobOrchestrator】任务达到最大重试次数: JobID={job.id}")

        if last_exception:
            logger.error(
                f"【JobOrchestrator】任务最终失败: JobID={job.id}, {type(last_exception).__name__}: {last_exception}"
            )
            try:
                await self._job_service.update_job_status(job.id, JobStatusEnum.STOP.code)
                logger.info(f"【JobOrchestrator】任务状态已设置为停止: JobID={job.id}")
            except Exception as e:
                logger.error(f"【JobOrchestrator】更新任务状态失败: JobID={job.id}, {type(e).__name__} - {e}")
