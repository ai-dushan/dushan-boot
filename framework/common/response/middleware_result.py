"""
中间件响应工具
=============
Role: 中间件层直接构造错误应答（不经过异常处理器）
Deps: ORJSONResponse
Called-by: 安全/限流等中间件
"""

from typing import Any

from fastapi import status
from fastapi.responses import ORJSONResponse


class MiddlewareResult:
    """中间件响应工具类"""

    @staticmethod
    def error_response(
        code: int = -1, msg: str = "请求失败", data: Any = None, **kwargs
    ) -> ORJSONResponse:
        """创建中间件错误响应"""
        result = {"code": code, "msg": msg, "data": data, **kwargs}

        return ORJSONResponse(
            status_code=status.HTTP_200_OK,
            content=result,
        )
