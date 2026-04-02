from collections.abc import Callable
from typing import Any

from framework.starter_scanner.config.constants import ScannerConstants

__all__ = ["scanner", "ComponentScanner"]


class ComponentScanner:
    @staticmethod
    def create_component_decorator(
            default_component_type: str,
            **default_details: Any,
    ) -> Callable:
        """创建组件装饰器工厂"""

        def decorator_factory(_cls: type | None = None, **kwargs: Any) -> Callable[[type], type]:
            """装饰器工厂函数"""

            def wrapper(cls: type) -> type:
                """类装饰器"""
                details = default_details.copy()
                details.update(kwargs)

                cls.__component_metadata__ = {
                    ScannerConstants.COMPONENT_TYPE_KEY: details.pop(
                        ScannerConstants.COMPONENT_TYPE_KEY, default_component_type
                    ),
                    ScannerConstants.NAME_KEY: details.pop(ScannerConstants.NAME_KEY, cls.__name__),
                    ScannerConstants.MODULE_KEY: cls.__module__.split(".")[0],
                    ScannerConstants.DETAILS_KEY: details,
                }
                return cls

            if _cls is None:
                return wrapper
            return wrapper(_cls)

        return decorator_factory

    @staticmethod
    def scanner(_cls: type | None = None, **metadata: Any) -> Callable[[type], type]:
        """通用组件扫描装饰器"""

        def wrap(cls: type) -> type:
            """类装饰器包装函数"""
            comp_type = metadata.pop(ScannerConstants.COMPONENT_TYPE_KEY, ScannerConstants.DEFAULT_COMPONENT_TYPE)

            if ScannerConstants.SYSTEM_KEY not in metadata:
                from framework.starter_scanner.exception.scanner_error_codes import ScannerErrorCodes
                from framework.starter_scanner.exception.scanner_exception import ScannerException

                raise ScannerException(
                    error_code=ScannerErrorCodes.SCANNER_CONFIG_ERROR,
                    msg=f"scanner 装饰器缺少必填参数 'system' (类: {cls.__name__})",
                )

            cls.__component_metadata__ = {
                ScannerConstants.COMPONENT_TYPE_KEY: comp_type,
                ScannerConstants.NAME_KEY: metadata.pop(ScannerConstants.NAME_KEY, cls.__name__),
                ScannerConstants.MODULE_KEY: cls.__module__.split(".")[0],
                ScannerConstants.DETAILS_KEY: metadata,
            }
            return cls

        if _cls is None:
            return wrap
        return wrap(_cls)


# 对外暴露的装饰器
scanner = ComponentScanner.scanner
