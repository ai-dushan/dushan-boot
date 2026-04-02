from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.exceptions.server_exception import ServerException
from framework.starter_scanner.exception.scanner_error_codes import ScannerErrorCodes


class ScannerException(ServerException):
    """扫描器模块基础异常"""

    log_level = "ERROR"
    retryable = False

    def __init__(
            self,
            error_code: ErrorCode | None = None,
            msg: str | None = None,
            message_key: str | None = None,
    ):
        super().__init__(
            error_code=error_code or ScannerErrorCodes.SCANNER_ERROR,
            msg=msg,
            message_key=message_key,
        )
