"""
异常响应构建器
=============
Role: 构建标准化 JSON 错误响应（含 debug 模式堆栈信息）
Deps: ErrorCode / BaseBusinessException / AppSettings
Called-by: 全局异常处理器 register_exception_handlers
"""

import time
import traceback
from typing import Any

from framework.common.config.env_loader import EnvLoader
from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.exceptions.base_business_exception import (
    BaseBusinessException,
)
from server.config.app_settings import AppSettings


class ExceptionResponseBuilder:
    """异常响应构建器：构建标准化的 JSON 错误响应。"""

    @staticmethod
    def _is_debug_mode() -> bool:
        return EnvLoader.get_config(AppSettings).debug

    @staticmethod
    def build(
        error_code: ErrorCode,
        msg: str,
        data: Any = None,
        exc: Exception | None = None,
    ) -> dict[str, Any]:
        """构建标准化错误响应体"""
        response: dict[str, Any] = {
            "code": error_code.code,
            "msg": msg,
            "data": data,
            "timestamp": int(time.time()),
        }

        # 可重试标记
        if isinstance(exc, BaseBusinessException) and exc.retryable:
            response["retryable"] = True
            if exc.retry_after is not None:
                response["retry_after"] = exc.retry_after

        # debug 模式：附加调试信息
        if ExceptionResponseBuilder._is_debug_mode() and exc is not None:
            debug_info: dict[str, Any] = {
                "exception_type": type(exc).__name__,
            }
            if isinstance(exc, BaseBusinessException):
                if exc.context:
                    debug_info["context"] = exc.context
                if exc.__cause__:
                    debug_info["cause"] = (
                        f"{type(exc.__cause__).__name__}: {exc.__cause__}"
                    )
            debug_info["stacktrace"] = traceback.format_exception(
                type(exc), exc, exc.__traceback__
            )
            response["debug"] = debug_info

        return response
