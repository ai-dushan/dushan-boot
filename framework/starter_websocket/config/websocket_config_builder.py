"""WebSocket 配置构建器"""

from framework.common.config.env_loader import EnvLoader
from framework.starter_di.decorators.components import config_builder
from framework.starter_websocket.config.websocket_settings import WebSocketSettings


@config_builder
class WebSocketConfigBuilder:
    """WebSocket 配置构建器"""

    @classmethod
    def _get_config(cls) -> WebSocketSettings:
        return EnvLoader.get_config(WebSocketSettings)

    @classmethod
    def is_enabled(cls) -> bool:
        return cls._get_config().enable

    @classmethod
    def get_path(cls) -> str:
        return cls._get_config().path

    @classmethod
    def is_login_required(cls) -> bool:
        return cls._get_config().login_required

    @classmethod
    def get_allowed_origins(cls) -> list[str]:
        return cls._get_config().allowed_origins

    @classmethod
    def is_heartbeat_enabled(cls) -> bool:
        return cls._get_config().heartbeat_enabled

    @classmethod
    def get_heartbeat_interval(cls) -> int:
        return cls._get_config().heartbeat_interval
