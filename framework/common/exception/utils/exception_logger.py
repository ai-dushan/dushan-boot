"""
异常日志记录器
=============
Role: 根据异常类型和 log_level 分级记录日志（error/warning）
Deps: loguru / BaseBusinessException
Called-by: 全局异常处理器 register_exception_handlers
"""

from loguru import logger

from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.exceptions.base_business_exception import (
    BaseBusinessException,
)


class ExceptionLogger:
    """异常日志记录器：根据异常类型和级别分级记录日志。"""

    @staticmethod
    def log(exc: Exception, error_code: ErrorCode, msg: str, path: str) -> None:
        """根据异常的 log_level 分级记录日志"""
        if isinstance(exc, BaseBusinessException):
            level = exc.log_level.lower()
            if level == "error":
                logger.opt(exception=exc).error(
                    f"业务异常: {error_code.code}, 消息: {msg}，路径: {path}"
                )
            else:
                log_func = getattr(logger, level, logger.warning)
                log_func(f"业务异常: {error_code.code}, 消息: {msg}，路径: {path}")
        else:
            logger.opt(exception=exc).error(
                f"系统异常: {error_code.code}, 消息: {msg}，路径: {path}"
            )
