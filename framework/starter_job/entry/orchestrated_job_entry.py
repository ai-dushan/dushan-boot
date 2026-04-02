from loguru import logger

from framework.starter_di.starter.di_bootstrap import get_bean
from framework.starter_job.service.job_orchestrator_service import JobOrchestratorService


async def orchestrated_job_entry(job_id: int, handler_name: str, handler_param: str | None) -> None:
    """APScheduler 调度的统一入口点"""
    logger.debug(f"【JobEntry】接收调度任务: JobID={job_id}, Handler={handler_name}")
    try:
        orchestrator = get_bean(bean_type=JobOrchestratorService)
        if not orchestrator:
            logger.error(f"【JobEntry】无法获取 JobOrchestratorService: JobID={job_id}")
            return

        await orchestrator.orchestrate(job_id=job_id, handler_name=handler_name, handler_param=handler_param)
    except (ValueError, TypeError, AttributeError) as e:
        logger.error(f"【JobEntry】任务编排异常: JobID={job_id}, {type(e).__name__} - {e}")
