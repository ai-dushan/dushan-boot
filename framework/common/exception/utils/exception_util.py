"""
异常工具类
=========
Role: 从异常中提取 ErrorCode / 错误消息 / message_key
Deps: GlobalErrorCodeConstants / BaseBusinessException
Called-by: 全局异常处理器 register_exception_handlers
"""

from framework.common.exception.constants.global_error_code_constants import (
    GlobalErrorCodeConstants,
)
from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.exceptions.base_business_exception import (
    BaseBusinessException,
)


class ExceptionUtil:
    """异常工具类：提取 ErrorCode 与错误消息。"""

    # 性能优化：使用字典映射替代多个 if，O(1) 查找
    _STATUS_CODE_TO_ERROR_CODE: dict[int, ErrorCode] = {
        400: GlobalErrorCodeConstants.BAD_REQUEST,
        401: GlobalErrorCodeConstants.UNAUTHORIZED,
        403: GlobalErrorCodeConstants.FORBIDDEN,
        404: GlobalErrorCodeConstants.NOT_FOUND,
        405: GlobalErrorCodeConstants.METHOD_NOT_ALLOWED,
        409: GlobalErrorCodeConstants.CONFLICT,
        422: GlobalErrorCodeConstants.VALIDATION_ERROR,
        429: GlobalErrorCodeConstants.TOO_MANY_REQUESTS,
    }

    @staticmethod
    def get_error_code(exc: Exception) -> ErrorCode:
        """获取异常的错误码（性能优化：O(1) 查找）"""
        if isinstance(exc, BaseBusinessException):
            return exc.error_code
        # 兼容 FastAPI/Starlette HTTPException：按 status_code 映射为通用错误码
        status_code = getattr(exc, "status_code", None)
        if isinstance(status_code, int):
            return ExceptionUtil._STATUS_CODE_TO_ERROR_CODE.get(
                status_code, GlobalErrorCodeConstants.INTERNAL_SERVER_ERROR
            )
        return GlobalErrorCodeConstants.INTERNAL_SERVER_ERROR

    @staticmethod
    def get_error_msg(exc: Exception) -> str:
        if isinstance(exc, BaseBusinessException):
            return exc.msg or (exc.error_code.msg or "")
        detail = getattr(exc, "detail", None)
        if isinstance(detail, str) and detail:
            return detail
        return str(exc)

    @staticmethod
    def get_message_key(exc: Exception) -> str | None:
        if isinstance(exc, BaseBusinessException):
            return exc.message_key

        error_code = ExceptionUtil.get_error_code(exc)
        return error_code.message_key
