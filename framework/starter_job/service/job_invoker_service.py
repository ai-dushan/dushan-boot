import asyncio
from typing import Any

from loguru import logger

from framework.common.utils.date.date_utils import DateUtils
from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject
from framework.starter_job.enum.job_execution_status import JobExecutionStatus
from framework.starter_job.handler.job_handler import JobHandler
from framework.starter_job.spi.job_log_service_provider import JobLogServiceProvider
from framework.starter_job.util.log_util import update_log_result


@framework
class JobInvokerService:
    """任务调用器，执行单次任务尝试并完整记录日志"""

    _job_log_service: JobLogServiceProvider = Inject()

    def __init__(self):
        self._date_utils = DateUtils()

    async def invoke(self, job: Any, handler: JobHandler, attempt: int) -> tuple[JobExecutionStatus, Any]:
        """执行单次任务调用，返回 (执行状态, 执行结果或异常对象)"""
        log_id: int | None = None
        start_time = self._date_utils.now()

        context = {
            "job_id": job.id,
            "handler_name": job.handler_name,
            "attempt": attempt,
            "handler_param": getattr(job, "handler_param", None),
            "retry_count": getattr(job, "retry_count", None),
            "retry_interval": getattr(job, "retry_interval", None),
        }

        try:
            log_id = await self._job_log_service.create_job_log(
                job_id=job.id,
                begin_time=start_time,
                job_handler_name=job.handler_name,
                job_handler_param=job.handler_param,
                execute_index=attempt,
            )

            should_continue = await handler.pre_execute(context)
            if should_continue is False:
                end_time = self._date_utils.now()
                duration = int((end_time - start_time).total_seconds() * 1000)
                await update_log_result(
                    log_id,
                    end_time,
                    duration,
                    True,
                    "[任务被处理器前置检查跳过]",
                    None,
                    job_log_service=self._job_log_service,
                )
                logger.info(f"【JobInvoker】任务被跳过: JobID={job.id}, 尝试={attempt}")
                return JobExecutionStatus.SKIPPED, None

            timeout_ms = handler.get_timeout()
            if timeout_ms is not None and timeout_ms > 0:
                result_data = await asyncio.wait_for(
                    handler.execute(param=job.handler_param, context=context), timeout=timeout_ms / 1000.0
                )
            else:
                result_data = await handler.execute(param=job.handler_param, context=context)

            try:
                await handler.post_execute(result_data, context)
            except (TypeError, ValueError, AttributeError, RuntimeError) as e:
                logger.error(f"【JobInvoker】post_execute 异常: JobID={job.id}, {type(e).__name__} - {e}")

            end_time = self._date_utils.now()
            duration = int((end_time - start_time).total_seconds() * 1000)
            await update_log_result(
                log_id, end_time, duration, True, result_data, None, job_log_service=self._job_log_service
            )

            logger.info(f"【JobInvoker】任务执行成功: JobID={job.id}, 尝试={attempt}")
            return JobExecutionStatus.SUCCESS, result_data

        except asyncio.CancelledError:
            raise
        except Exception as e:
            final_status = JobExecutionStatus.FAILED
            try:
                final_status = await handler.on_error(e, context)
            except (TypeError, ValueError, AttributeError, RuntimeError) as hook_err:
                logger.error(f"【JobInvoker】on_error 处理失败: JobID={job.id}, {type(hook_err).__name__} - {hook_err}")

            end_time = self._date_utils.now()
            duration = int((end_time - start_time).total_seconds() * 1000)
            if log_id:
                await update_log_result(
                    log_id, end_time, duration, False, None, e, job_log_service=self._job_log_service
                )

            logger.error(f"【JobInvoker】任务执行失败: JobID={job.id}, 尝试={attempt}, {type(e).__name__}: {e}")
            return final_status, e
