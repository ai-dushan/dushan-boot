from collections.abc import Callable
from typing import Any

from loguru import logger

from framework.starter_scanner.exception.scanner_error_codes import ScannerErrorCodes
from framework.starter_scanner.exception.scanner_exception import ScannerException


class ComponentRegistration:
    """组件注册器"""

    @staticmethod
    def register_component(component_class: type[Any]) -> type[Any]:
        """显式注册组件类"""
        if not hasattr(component_class, "__component_metadata__"):
            raise ScannerException(
                error_code=ScannerErrorCodes.SCANNER_MISSING_METADATA,
                msg=f"组件 {component_class.__name__} 缺少 __component_metadata__ 属性，"
                    f"请使用 @service、@mapper 等装饰器",
            )

        from framework.starter_scanner.core.scanner_registry import ScannerRegistry

        ScannerRegistry.register_pending(component_class)

        logger.debug(f"【ComponentRegistration】显式注册组件: {component_class.__name__}")
        return component_class

    @staticmethod
    def register_components(*component_classes: type[Any]) -> None:
        """批量注册组件类"""
        for component_class in component_classes:
            ComponentRegistration.register_component(component_class)
        logger.info(f"【ComponentRegistration】批量注册 {len(component_classes)} 个组件")

    @staticmethod
    def register_module(module_name: str) -> Callable[[type[Any]], type[Any]]:
        """创建模块注册装饰器"""

        def decorator(cls: type[Any]) -> type[Any]:
            if not hasattr(cls, "__component_metadata__"):
                logger.warning(f"【ComponentRegistration】类 {cls.__name__} 没有组件元数据，跳过显式注册")
                return cls

            metadata = cls.__component_metadata__
            metadata["module"] = module_name

            ComponentRegistration.register_component(cls)
            return cls

        return decorator
