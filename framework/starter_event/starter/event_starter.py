"""
事件系统启动器 — 初始化事件总线并自动发现处理器。

职责：创建 EventBus / 从 ScannerRegistry 发现 @event 处理器 / 自动注册
依赖：InjectorContainer / EventBus / ScannerRegistry
被调用：应用启动流程
"""

from typing import Any

from loguru import logger

from framework.starter_di.core.container.injector_container import InjectorContainer
from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject
from framework.starter_di.exception.di_exception import DiContainerException, DiInjectionException
from framework.starter_event.core.bus.event_bus import EventBus
from framework.starter_event.exception.event_error_code_constants import EventErrorCodeConstants
from framework.starter_event.exception.event_exception import EventException
from framework.starter_scanner.core.scanner_registry import ScannerRegistry


@framework
class EventStarter:
    """事件系统启动器"""

    container: InjectorContainer = Inject()

    def __init__(self):
        self._event_bus = EventBus()

    @property
    def event_bus(self) -> EventBus:
        return self._event_bus

    async def initialize(self) -> None:
        """初始化事件系统"""
        logger.info("【EventStarter】开始初始化事件系统...")
        await self._discover_handlers()
        logger.info("【EventStarter】事件系统初始化完成")

    async def _discover_handlers(self) -> None:
        """发现并注册所有事件处理器"""
        try:
            event_handlers: list[type[Any]] = ScannerRegistry.get_components(component_type="event")
        except (ImportError, AttributeError) as e:
            raise EventException(
                error_code=EventErrorCodeConstants.EVENT_INIT_FAILED,
                msg=f"获取事件处理器组件失败: {e}",
            ) from e

        if not event_handlers:
            logger.debug("【EventStarter】未发现任何事件处理器")
            return

        registered_count = 0
        failed_handlers: list[str] = []

        for handler_class in event_handlers:
            try:
                handler_instance = self.container.get_instance(handler_class)
                if handler_instance:
                    if hasattr(handler_instance, "register") and callable(handler_instance.register):
                        await handler_instance.register()
                    registered_count += 1
                else:
                    failed_handlers.append(handler_class.__name__)
            except (DiContainerException, DiInjectionException) as e:
                logger.error(f"【EventStarter】注册事件处理器 {handler_class.__name__} 时出错: {e}")
                failed_handlers.append(handler_class.__name__)

        if failed_handlers and registered_count == 0:
            raise EventException(
                error_code=EventErrorCodeConstants.EVENT_INIT_FAILED,
                msg=f"事件系统初始化失败，所有处理器注册均失败: {', '.join(failed_handlers)}",
            )

        logger.info(f"【EventStarter】共注册 {registered_count} 个事件处理器")

    async def shutdown(self) -> None:
        """关闭事件系统"""
        await self._event_bus.clear_all_subscriptions()
        logger.info("【EventStarter】事件系统已关闭")
