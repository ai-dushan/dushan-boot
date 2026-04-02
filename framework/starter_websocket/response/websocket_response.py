import time
from typing import Any

from pydantic import BaseModel

from framework.common.exception.core.error_code import ErrorCode


class WebSocketResponse(BaseModel):
    """WebSocket 响应模型"""

    success: bool = True
    type: str
    payload: dict[str, Any] | None = None
    msg: str | None = None
    code: int = 0
    request_id: str | None = None
    timestamp: float = None

    def model_post_init(self, __context) -> None:
        if self.timestamp is None:
            self.timestamp = time.time()

    def to_json(self) -> str:
        """序列化为 JSON 字符串"""
        return self.model_dump_json(exclude_none=True)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return self.model_dump(exclude_none=True)

    @classmethod
    def success_response(
            cls, type: str, payload: dict[str, Any] = None, request_id: str | None = None
    ) -> "WebSocketResponse":
        """创建成功响应"""
        return cls(success=True, type=type, payload=payload, request_id=request_id)

    @classmethod
    def error_response(
            cls, type: str, message: str, code: int = 0, request_id: str | None = None
    ) -> "WebSocketResponse":
        """创建错误响应"""
        return cls(success=False, type=type, msg=message, code=code, request_id=request_id)

    @classmethod
    def from_error_code(
            cls, error_code: ErrorCode, type: str = "error", payload: dict[str, Any] = None
    ) -> "WebSocketResponse":
        """从 ErrorCode 创建错误响应"""
        return cls(success=False, type=type, msg=error_code.msg, code=error_code.code, payload=payload)
