from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.exceptions.configuration_exception import ConfigurationException
from framework.common.exception.exceptions.server_exception import ServerException
from framework.starter_di.exception.di_error_code_constants import DiErrorCodeConstants


class DiException(ServerException):
    """依赖注入基础异常"""

    log_level = "ERROR"
    retryable = False

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or DiErrorCodeConstants.DI_ERROR,
            msg=msg,
            message_key=message_key,
        )


class DiContainerException(DiException):
    """DI 容器异常"""

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or DiErrorCodeConstants.DI_CONTAINER_NOT_INITIALIZED,
            msg=msg,
            message_key=message_key,
        )


class DiInjectionException(DiException):
    """依赖注入异常"""

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or DiErrorCodeConstants.DI_INJECT_FAILED,
            msg=msg,
            message_key=message_key,
        )


class DiRegistrationException(DiException):
    """DI 组件注册异常"""

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or DiErrorCodeConstants.DI_DUPLICATE_REGISTRATION,
            msg=msg,
            message_key=message_key,
        )


class DiStateException(DiException):
    """DI 状态管理异常"""

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or DiErrorCodeConstants.DI_STATE_MANAGER_NOT_READY,
            msg=msg,
            message_key=message_key,
        )


class DiConfigException(ConfigurationException):
    """DI 配置注入异常"""

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or DiErrorCodeConstants.DI_CONFIG_NOT_FOUND,
            msg=msg,
            message_key=message_key,
        )


class DiLifecycleException(DiException):
    """DI 生命周期异常"""

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or DiErrorCodeConstants.DI_ASYNC_POST_CONSTRUCT,
            msg=msg,
            message_key=message_key,
        )
