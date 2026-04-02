"""
基础业务异常
===========
Role: 所有业务异常基类，携带 ErrorCode + msg + i18n + format_args
Deps: ErrorCode
Called-by: ServiceException / AuthException 等子类
"""

from typing import Any, Sequence

from framework.common.exception.core.error_code import ErrorCode


class BaseBusinessException(Exception):
    """
    基础业务异常（统一携带 ErrorCode / msg / message_key / format_args）。

    format_args 的双重作用：
      1. 格式化 self.msg（作为 i18n 不可用时的回退值 / str(exc) / 日志输出）
      2. 保存参数供异常处理器传递给 i18n 翻译层进行参数化翻译
    """

    # ---- 子类可覆盖的类属性 ----
    log_level: str = "WARNING"
    retryable: bool = False
    retry_after: int | None = None

    def __init__(
        self,
        error_code: ErrorCode,
        msg: str | None = None,
        message_key: str | None = None,
        cause: Exception | None = None,
        context: dict[str, Any] | None = None,
        format_args: Sequence[Any] | None = None,
    ):
        self.error_code = error_code
        self.message_key = message_key or error_code.message_key
        self.context = context or {}
        self.format_args: list[Any] = list(format_args) if format_args else []

        # 确定原始消息模板，并用 format_args 格式化
        raw_msg = msg or error_code.msg or ""
        if self.format_args:
            try:
                raw_msg = raw_msg.format(*self.format_args)
            except (IndexError, KeyError):
                pass  # 占位符与参数不匹配时，保留原始消息

        self.msg = raw_msg
        super().__init__(self.msg)
        if cause is not None:
            self.__cause__ = cause
