from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.exceptions.configuration_exception import ConfigurationException
from framework.common.exception.exceptions.server_exception import ServerException
from framework.starter_database.exception.database_error_code_constants import DatabaseErrorCodeConstants


class DatabaseException(ServerException):
    """数据库基础异常"""

    log_level = "ERROR"

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or DatabaseErrorCodeConstants.DATABASE_ERROR,
            msg=msg,
            message_key=message_key,
        )


class DatabaseConfigException(ConfigurationException):
    """数据库配置异常"""

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or DatabaseErrorCodeConstants.DATABASE_URL_REQUIRED,
            msg=msg,
            message_key=message_key,
        )


class DatabaseSessionException(DatabaseException):
    """数据库会话异常"""

    retryable = False

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or DatabaseErrorCodeConstants.DATABASE_SESSION_NOT_INITIALIZED,
            msg=msg,
            message_key=message_key,
        )


class DatabaseIdGenerationException(DatabaseException):
    """ID 生成异常"""

    retryable = False

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or DatabaseErrorCodeConstants.DATABASE_SNOWFLAKE_CLOCK_BACKWARDS,
            msg=msg,
            message_key=message_key,
        )
