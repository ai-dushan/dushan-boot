from loguru import logger

from framework.starter_di.core.container.container_utils import get_application_context
from framework.starter_di.core.container.injector_container import InjectorContainer
from framework.starter_di.core.state.state_manager import StateManager
from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject
from framework.starter_job.handler.job_handler import JobHandler
from framework.starter_job.handler.job_handler_registry import JobHandlerRegistry
from framework.starter_job.state.job_state_keys import JOB_HANDLER_REGISTRY_KEY
from framework.starter_scanner.core.scanner_registry import ScannerRegistry


@framework
class JobHandlerRegistrar:
    """任务处理器自动注册服务"""

    _container: InjectorContainer = Inject()
    _job_handler_registry: JobHandlerRegistry = Inject()

    def __init__(self):
        self._application_context = get_application_context()

    async def register_all(self) -> None:
        """使用 ScannerRegistry 自动发现并注册所有 JobHandler"""
        logger.info("【JobHandlerRegistrar】开始自动发现和注册 Job Handlers...")
        registered_count = 0

        job_classes = ScannerRegistry.get_components(component_type="job")
        if not job_classes:
            logger.info("【JobHandlerRegistrar】未发现任何 'job' 类型的组件")
            return

        for job_class in job_classes:
            if issubclass(job_class, JobHandler):
                try:
                    handler_name = job_class.__name__
                    handler_instance = self._container.get_instance(job_class)

                    if handler_instance:
                        self._job_handler_registry.register(handler_name, handler_instance)
                        logger.debug(f"【JobHandlerRegistrar】已注册: {handler_name}")
                        registered_count += 1
                    else:
                        logger.info(f"【JobHandlerRegistrar】无法获取实例: {handler_name}")

                except (TypeError, AttributeError, KeyError) as e:
                    logger.error(f"【JobHandlerRegistrar】注册失败: {job_class.__name__}, {type(e).__name__} - {e}")
            else:
                logger.info(f"【JobHandlerRegistrar】{job_class.__name__} 不是 JobHandler 子类，跳过")

        logger.info(
            f"【JobHandlerRegistrar】注册完成，共 {registered_count} 个: "
            f"{list(self._job_handler_registry.get_all().keys())}"
        )

        state_manager = self._application_context.get_bean(bean_type=StateManager)
        state_manager.register_state(JOB_HANDLER_REGISTRY_KEY, self._job_handler_registry)
        logger.debug("【JobHandlerRegistrar】JobHandlerRegistry 已注册到 StateManager")
