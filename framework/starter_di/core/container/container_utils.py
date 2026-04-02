from framework.starter_di.core.container.application_context import ApplicationContext
from framework.starter_di.core.container.injector_container import InjectorContainer
from framework.starter_di.exception.di_error_code_constants import DiErrorCodeConstants
from framework.starter_di.exception.di_exception import DiContainerException


def get_application_context() -> ApplicationContext:
    """获取应用上下文"""
    if ApplicationContext._instance is None:
        raise DiContainerException(
            error_code=DiErrorCodeConstants.DI_CONTEXT_NOT_INITIALIZED,
            msg="ApplicationContext 未初始化，请先调用 ApplicationContext.initialize() 或 DiBootstrap.initialize()",
        )
    return ApplicationContext._instance


def get_injector_container() -> InjectorContainer:
    """获取注入器容器"""
    app_context = get_application_context()
    container = app_context.get_injector_container()
    if container is None:
        raise DiContainerException(
            error_code=DiErrorCodeConstants.DI_CONTAINER_NOT_INITIALIZED,
            msg="InjectorContainer 未初始化：请先完成 ApplicationContext.initialize / DiBootstrap.initialize",
        )
    return container
