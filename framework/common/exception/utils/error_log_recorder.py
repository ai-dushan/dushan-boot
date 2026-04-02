"""
错误日志数据库记录器
==================
Role: 将异常记录到数据库（通过 ApiErrorLogServiceDelegate）
Deps: starter_di / starter_web
Called-by: 全局异常处理器 register_exception_handlers
"""

from fastapi import Request
from loguru import logger


class ErrorLogRecorder:
    """错误日志数据库记录器"""

    _error_log_service = None

    @classmethod
    def _get_error_log_service(cls):
        """懒加载获取错误日志服务"""
        if cls._error_log_service is None:
            try:
                from framework.starter_di.core.container.container_utils import (
                    get_application_context,
                )
                from framework.starter_web.api_log.core.service.api_error_log_service_delegate import (
                    ApiErrorLogServiceDelegate,
                )

                app_context = get_application_context()
                cls._error_log_service = app_context.get_bean(
                    bean_type=ApiErrorLogServiceDelegate
                )
            except Exception:
                pass
        return cls._error_log_service

    @classmethod
    async def try_record(
        cls, request: Request, exc: Exception, error_code, msg: str
    ) -> None:
        """尝试记录错误日志到数据库（失败不影响响应）"""
        try:
            service = cls._get_error_log_service()
            if service:
                await service.log_error(
                    request=request,
                    exception=exc,
                    result_code=error_code.code,
                    result_msg=msg,
                )
        except Exception as e:
            logger.debug(f"【ErrorLogRecorder】记录错误日志失败（不影响响应）: {e}")
