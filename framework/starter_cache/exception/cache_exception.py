from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.exceptions.configuration_exception import ConfigurationException
from framework.common.exception.exceptions.server_exception import ServerException
from framework.starter_cache.exception.cache_error_code_constants import CacheErrorCodeConstants


class CacheException(ServerException):
    """缓存操作基础异常类"""

    log_level = "ERROR"
    retryable = True

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or CacheErrorCodeConstants.CACHE_ERROR,
            msg=msg,
            message_key=message_key,
        )


class CacheConnectionError(CacheException):
    """缓存连接异常"""

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or CacheErrorCodeConstants.CACHE_CONNECTION_FAILED,
            msg=msg,
            message_key=message_key,
        )


class CacheConfigError(ConfigurationException):
    """缓存配置异常"""

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or CacheErrorCodeConstants.CACHE_CONFIG_ERROR,
            msg=msg,
            message_key=message_key,
        )


class CacheSerializationError(CacheException):
    """缓存序列化/反序列化异常"""

    retryable = False

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or CacheErrorCodeConstants.CACHE_SERIALIZATION_FAILED,
            msg=msg,
            message_key=message_key,
        )


class CacheLockError(CacheException):
    """缓存锁异常"""

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or CacheErrorCodeConstants.CACHE_LOCK_ACQUIRE_FAILED,
            msg=msg,
            message_key=message_key,
        )


class CacheOperationError(CacheException):
    """缓存操作异常"""

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or CacheErrorCodeConstants.CACHE_OPERATION_FAILED,
            msg=msg,
            message_key=message_key,
        )
