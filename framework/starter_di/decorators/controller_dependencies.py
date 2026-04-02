from collections.abc import Callable
from typing import Any, TypeVar

from fastapi import Depends
from loguru import logger

from framework.starter_di.core.container.container_utils import get_injector_container
from framework.starter_di.exception.di_error_code_constants import DiErrorCodeConstants
from framework.starter_di.exception.di_exception import DiContainerException, DiInjectionException

T = TypeVar("T")


class DependsInject:
    """依赖注入标记类，用于 FastAPI 的参数注入"""

    def __init__(self, service_class: type[T]):
        self.service_class = service_class
        self.dependency = _inject(service_class)

    def __call__(self) -> Any:
        return Depends(self.dependency)


def _inject(service_class: type[T]) -> Callable[[], T]:
    def dependency() -> T:
        try:
            return get_injector_container().get_instance(service_class)
        except (DiInjectionException, DiContainerException):
            raise
        except (TypeError, ValueError, RuntimeError) as e:
            logger.error(f"【ControllerDependencies】注入服务 {service_class.__name__} 失败")
            raise DiInjectionException(
                error_code=DiErrorCodeConstants.DI_SERVICE_INJECT_FAILED,
                msg=f"无法注入服务 {service_class.__name__}",
            ) from e

    dependency.__name__ = f"inject_{service_class.__name__}"
    return dependency


def inject(service_class: type[T]) -> Callable[[], T]:
    """创建可直接用于 FastAPI Depends 的依赖注入函数"""
    return _inject(service_class)
