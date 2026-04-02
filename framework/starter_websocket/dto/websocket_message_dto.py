from typing import Any

from pydantic import BaseModel


class WebSocketMessageDTO(BaseModel):
    """WebSocket 消息数据传输对象"""

    type: str
    payload: dict[str, Any] | None = None
    sender_id: str | None = None
    receiver_id: str | None = None
    group_id: str | None = None
    timestamp: float | None = None
