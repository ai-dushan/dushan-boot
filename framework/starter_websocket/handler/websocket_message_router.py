from loguru import logger

from framework.starter_di.core.container.container_utils import get_injector_container
from framework.starter_di.decorators.components import framework
from framework.starter_scanner.core.scanner_registry import ScannerRegistry
from framework.starter_websocket.constant.websocket_constants import WebSocketConstants
from framework.starter_websocket.handler.abstract_message_handler import AbstractMessageHandler


@framework
class WebSocketMessageRouter:
    """WebSocket 消息路由器"""

    def __init__(self):
        self._handler_map: dict[str, AbstractMessageHandler] = {}
        self._initialized: bool = False

    def initialize(self) -> None:
        """初始化路由器，扫描并注册所有消息处理器"""
        if self._initialized:
            return

        logger.info(f"{WebSocketConstants.LOG_PREFIX_ROUTER} 开始初始化...")

        handler_classes = self._find_all_handler_classes()
        if not handler_classes:
            logger.warning(f"{WebSocketConstants.LOG_PREFIX_ROUTER} 未发现任何消息处理器")
            self._initialized = True
            return

        container = get_injector_container()
        for handler_class in handler_classes:
            self._register_handler(container, handler_class)

        self._initialized = True
        logger.info(f"{WebSocketConstants.LOG_PREFIX_ROUTER} 初始化完成，共注册 {len(self._handler_map)} 个处理器")

    def _register_handler(self, container, handler_class: type) -> None:
        """注册单个处理器"""
        try:
            handler_instance = container.get_instance(handler_class)
            message_type = handler_instance.get_type()

            if not message_type:
                logger.warning(f"{WebSocketConstants.LOG_PREFIX_ROUTER} 处理器 {handler_class.__name__} 未指定消息类型")
                return

            if message_type in self._handler_map:
                logger.warning(
                    f"{WebSocketConstants.LOG_PREFIX_ROUTER} 消息类型 '{message_type}' 的处理器被覆盖: "
                    f"{self._handler_map[message_type].__class__.__name__} -> {handler_class.__name__}"
                )

            self._handler_map[message_type] = handler_instance
            logger.debug(
                f"{WebSocketConstants.LOG_PREFIX_ROUTER} 注册处理器: [{message_type}] -> {handler_class.__name__}"
            )

        except (ImportError, AttributeError) as e:
            logger.error(
                f"{WebSocketConstants.LOG_PREFIX_ROUTER} 注册处理器 {handler_class.__name__} 失败(依赖问题): {e}"
            )
        except Exception as e:
            logger.error(f"{WebSocketConstants.LOG_PREFIX_ROUTER} 注册处理器 {handler_class.__name__} 失败: {e}")

    def _find_all_handler_classes(self) -> list[type]:
        """查找所有消息处理器类"""
        websocket_components = ScannerRegistry.get_components(component_type="websocket")

        handler_classes = []
        for cls in websocket_components:
            if issubclass(cls, AbstractMessageHandler) and cls is not AbstractMessageHandler:
                handler_classes.append(cls)

        return handler_classes

    def get_handler(self, message_type: str) -> AbstractMessageHandler | None:
        """根据消息类型获取对应的处理器"""
        if not self._initialized:
            self.initialize()
        return self._handler_map.get(message_type)

    def get_registered_types(self) -> list[str]:
        """获取所有已注册的消息类型"""
        return list(self._handler_map.keys())
