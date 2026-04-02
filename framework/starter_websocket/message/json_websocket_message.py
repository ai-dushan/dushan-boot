import time
from typing import Any

from pydantic import BaseModel


class JsonWebSocketMessage(BaseModel):
    """JSON 格式的 WebSocket 消息"""

    type: str
    payload: dict[str, Any] | str | None = None
    request_id: str | None = None
    timestamp: float = None
    sender_id: str | None = None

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
    def from_json(cls, json_str: str) -> "JsonWebSocketMessage":
        """从 JSON 字符串反序列化"""
        return cls.model_validate_json(json_str)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "JsonWebSocketMessage":
        """从字典创建"""
        return cls.model_validate(data)

    @classmethod
    def create_pong(cls, request_id: str | None = None) -> "JsonWebSocketMessage":
        """创建 PONG 响应"""
        return cls(type="pong", request_id=request_id)

    @classmethod
    def create_error(cls, message: str, code: int = 0, request_id: str | None = None) -> "JsonWebSocketMessage":
        """创建错误响应"""
        return cls(type="error", payload={"message": message, "code": code}, request_id=request_id)
