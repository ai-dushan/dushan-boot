from fastapi import WebSocket
from loguru import logger

from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject
from framework.starter_websocket.config.websocket_config_builder import WebSocketConfigBuilder
from framework.starter_websocket.constant.websocket_constants import WebSocketConstants
from framework.starter_websocket.session.websocket_session_manager import WebSocketSessionManager
from framework.starter_websocket.util.websocket_framework_utils import WebSocketFrameworkUtils


@framework
class WebSocketConnectionLimiter:
    """WebSocket 连接限流器"""

    framework_utils: WebSocketFrameworkUtils = Inject()

    def check_limit(self, session_manager: WebSocketSessionManager, websocket: WebSocket) -> bool:
        """检查连接是否允许（True=允许，False=拒绝）"""
        max_total = WebSocketConfigBuilder.get_max_total_connections()
        current_total = session_manager.get_session_count()
        if current_total >= max_total:
            logger.warning(f"{WebSocketConstants.LOG_PREFIX_LIMITER} 总连接数已达上限: {current_total}/{max_total}")
            return False

        login_user = self.framework_utils.get_login_user(websocket)
        if login_user is None:
            return True

        user_id = getattr(login_user, "id", None)
        user_type = getattr(login_user, "user_type", 0)

        if user_id is not None:
            max_per_user = WebSocketConfigBuilder.get_max_connections_per_user()
            current_user = session_manager.get_user_session_count(user_type, user_id)
            if current_user >= max_per_user:
                logger.warning(
                    f"{WebSocketConstants.LOG_PREFIX_LIMITER} "
                    f"用户 {user_type}:{user_id} 连接数已达上限: "
                    f"{current_user}/{max_per_user}"
                )
                return False

        tenant_id = self.framework_utils.get_tenant_id(websocket)
        if tenant_id is not None:
            max_per_tenant = WebSocketConfigBuilder.get_max_connections_per_tenant()
            current_tenant = session_manager.get_tenant_session_count(tenant_id)
            if current_tenant >= max_per_tenant:
                logger.warning(
                    f"{WebSocketConstants.LOG_PREFIX_LIMITER} "
                    f"租户 {tenant_id} 连接数已达上限: "
                    f"{current_tenant}/{max_per_tenant}"
                )
                return False

        return True
