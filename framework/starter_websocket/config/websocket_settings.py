"""WebSocket 配置"""

from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings


class WebSocketSettings(BaseSettings):
    """WebSocket 配置"""

    enable: bool = Field(default=True, description="WebSocket 开关")
    path: str = Field(default="/ws", description="WebSocket 端点路径")
    sender_type: Literal["local"] = Field(default="local", description="消息发送类型")

    # 认证
    login_required: bool = Field(default=True, description="是否需要登录")
    auth_token_header: str = Field(default="Authorization", description="认证 Header")

    # 会话
    session_manager_enabled: bool = Field(default=True, description="启用会话管理器")
    allowed_origins: list[str] = Field(default_factory=lambda: ["*"], description="允许的来源")

    # 心跳
    heartbeat_enabled: bool = Field(default=True, description="启用心跳")
    heartbeat_interval: int = Field(default=30, description="心跳间隔（秒）")
    heartbeat_timeout: int = Field(default=90, description="心跳超时（秒）")

    # 连接限制
    max_connections_per_user: int = Field(default=5, description="每用户最大连接数")
    max_total_connections: int = Field(default=10000, description="最大总连接数")

    model_config = {"env_prefix": "WEBSOCKET_"}
