from loguru import logger

from framework.starter_di.core.state.state_manager import StateManager
from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject
from framework.starter_job.service.job_handler_registrar import JobHandlerRegistrar
from framework.starter_job.service.scheduler_manager import SchedulerManager
from framework.starter_job.spi.job_service_provider import JobServiceProvider
from framework.starter_job.state.job_state_keys import SCHEDULER_MANAGER_KEY, JOB_SERVICE_KEY


@framework
class JobStarter:
    """
    Job 启动器
    负责在应用启动时按正确顺序初始化所有任务调度组件
    """
    _state_manager: StateManager = Inject()
    _scheduler_manager: SchedulerManager = Inject()
    _job_handler_registrar: JobHandlerRegistrar = Inject()
    _job_service: JobServiceProvider = Inject()

    def __init__(self):
        self._initialized = False

    async def initialize(self) -> None:
        """初始化 Job 系统"""
        if self._initialized:
            logger.debug("【JobStarter】Job 系统已初始化，跳过")
            return

        logger.info("【JobStarter】开始初始化 Job 系统...")

        # 1. 注册 Job Handlers
        await self._job_handler_registrar.register_all()

        # 2. 启动调度器
        await self._scheduler_manager.start()

        # 3. 同步任务状态
        await self._job_service.sync_job()

        # 4. 注册到 StateManager
        self._state_manager.register_state(SCHEDULER_MANAGER_KEY, self._scheduler_manager)
        self._state_manager.register_state(JOB_SERVICE_KEY, self._job_service)
        logger.debug("【JobStarter】组件已注册到 StateManager")

        self._initialized = True
        logger.info("【JobStarter】Job 系统初始化完成")
