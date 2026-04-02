"""
标准 API 响应
============
Role: 统一响应封装（success/failure/from_error_code + Excel 下载）
Deps: ErrorCode
Called-by: 所有 Controller
"""

import io
from typing import ClassVar, Generic, TypeVar
from urllib.parse import quote

from pydantic import BaseModel, ConfigDict
from starlette.responses import StreamingResponse

from framework.common.exception.core.error_code import ErrorCode

T = TypeVar("T")


class Result(BaseModel, Generic[T]):
    """标准化 API 响应格式"""

    SUCCESS_CODE: ClassVar[int] = 0
    DEFAULT_ERROR_CODE: ClassVar[int] = -1
    DEFAULT_ERROR_MESSAGE: ClassVar[str] = "未知错误，请联系管理员"

    code: int
    data: T | None = None
    msg: str | None = None
    timestamp: int | None = None

    model_config = ConfigDict(populate_by_name=True)

    @classmethod
    def success(
        cls, data: T | None = None, msg: str | None = "操作成功", **kwargs
    ) -> "Result[T]":
        """创建成功响应"""
        return cls(code=cls.SUCCESS_CODE, data=data, msg=msg, **kwargs)

    @classmethod
    def failure(
        cls,
        msg: str = DEFAULT_ERROR_MESSAGE,
        code: int = DEFAULT_ERROR_CODE,
        data: T | None = None,
        **kwargs,
    ) -> "Result[T]":
        """创建失败响应"""
        return cls(code=code, data=data, msg=msg, **kwargs)

    @classmethod
    def from_error_code(cls, error_code: "ErrorCode", **kwargs) -> "Result[T]":
        """从错误码创建响应"""
        return cls(code=error_code.code, msg=error_code.msg, **kwargs)

    @staticmethod
    def excel_response(
        file_data: io.BytesIO, file_name: str = "export.xlsx"
    ) -> StreamingResponse:
        """创建 Excel 文件下载响应"""
        file_data.seek(0)
        encoded_name = quote(file_name)
        return StreamingResponse(
            content=file_data,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{encoded_name}",
                "Access-Control-Expose-Headers": "Content-Disposition",
            },
        )
