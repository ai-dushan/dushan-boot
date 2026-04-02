from framework.starter_di.core.state.state_key import StateKey
from framework.starter_di.enum.state_type import StateType
from framework.starter_job.handler.job_handler_registry import JobHandlerRegistry
from framework.starter_job.service.scheduler_manager import SchedulerManager
from framework.starter_job.spi.job_service_provider import JobServiceProvider

SCHEDULER_MANAGER_KEY = StateKey[SchedulerManager](
    "job_scheduler_manager",
    StateType.JOB,
    description="任务调度管理器"
)

JOB_SERVICE_KEY = StateKey[JobServiceProvider](
    "job_service",
    StateType.JOB,
    description="任务服务"
)

JOB_HANDLER_REGISTRY_KEY = StateKey[JobHandlerRegistry](
    "job_handler_registry",
    StateType.JOB,
    description="任务处理器注册表"
)
