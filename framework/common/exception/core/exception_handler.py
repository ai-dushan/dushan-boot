"""
全局异常处理器
=============
Role: 注册 FastAPI 异常处理器，统一错误响应
Deps: ExceptionUtil / ExceptionI18n / ExceptionLogger / ErrorLogRecorder
Called-by: starter_web 启动时调用
"""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from loguru import logger
from starlette.exceptions import HTTPException

from framework.common.exception.constants.global_error_code_constants import (
    GlobalErrorCodeConstants,
)
from framework.common.exception.exceptions.base_business_exception import (
    BaseBusinessException,
)
from framework.common.exception.utils.error_log_recorder import ErrorLogRecorder
from framework.common.exception.utils.exception_i18n import ExceptionI18n
from framework.common.exception.utils.exception_logger import ExceptionLogger
from framework.common.exception.utils.exception_util import ExceptionUtil
from framework.common.exception.utils.response_builder import ExceptionResponseBuilder


def register_exception_handlers(app: FastAPI) -> None:
    """注册全局异常处理器"""

    @app.exception_handler(HTTPException)
    async def _http_exception_handler(request: Request, exc: HTTPException):
        error_code = ExceptionUtil.get_error_code(exc)
        msg = ExceptionUtil.get_error_msg(exc)
        message_key = ExceptionUtil.get_message_key(exc)
        if message_key:
            msg = ExceptionI18n.translate(app, request, message_key, default=msg)

        logger.warning(
            f"HTTP异常: {exc.status_code}, code: {error_code.code}, msg: {msg}，路径: {request.url.path}"
        )
        return JSONResponse(
            status_code=200,
            content=ExceptionResponseBuilder.build(error_code, msg, exc=exc),
        )

    @app.exception_handler(RequestValidationError)
    async def _request_validation_exception_handler(
        request: Request, exc: RequestValidationError
    ):
        error_code = GlobalErrorCodeConstants.VALIDATION_ERROR
        msg = error_code.msg or "请求参数不正确"
        if error_code.message_key:
            msg = ExceptionI18n.translate(
                app, request, error_code.message_key, default=msg
            )
        logger.warning(
            f"参数校验异常: {msg}，路径: {request.url.path}，detail: {exc.errors()}"
        )
        return JSONResponse(
            status_code=200,
            content=ExceptionResponseBuilder.build(
                error_code, msg, data=exc.errors(), exc=exc
            ),
        )

    @app.exception_handler(BaseBusinessException)
    async def _business_exception_handler(request: Request, exc: BaseBusinessException):
        """业务异常处理器（ServiceException / SecurityException 等）"""
        error_code = ExceptionUtil.get_error_code(exc)
        msg = ExceptionUtil.get_error_msg(exc)
        message_key = ExceptionUtil.get_message_key(exc)
        if message_key:
            format_args = getattr(exc, "format_args", None)
            msg = ExceptionI18n.translate(
                app, request, message_key, default=msg, args=format_args
            )

        ExceptionLogger.log(exc, error_code, msg, request.url.path)
        await ErrorLogRecorder.try_record(request, exc, error_code, msg)
        return JSONResponse(
            status_code=200,
            content=ExceptionResponseBuilder.build(error_code, msg, exc=exc),
        )

    @app.exception_handler(500)
    async def _internal_server_error_handler(request: Request, exc: Exception):
        """兜底处理器：处理非业务的未知异常"""
        error_code = GlobalErrorCodeConstants.INTERNAL_SERVER_ERROR
        msg = ExceptionUtil.get_error_msg(exc)

        ExceptionLogger.log(exc, error_code, msg, request.url.path)
        await ErrorLogRecorder.try_record(request, exc, error_code, msg)
        return JSONResponse(
            status_code=200,
            content=ExceptionResponseBuilder.build(error_code, msg, exc=exc),
        )
