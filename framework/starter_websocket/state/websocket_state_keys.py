from framework.starter_di.core.state.state_key import StateKey
from framework.starter_websocket.group.group_manager import WebSocketGroupManager
from framework.starter_websocket.handler.websocket_message_handler import WebSocketMessageHandler
from framework.starter_websocket.handler.websocket_message_router import WebSocketMessageRouter
from framework.starter_websocket.sender.websocket_message_sender_factory import WebSocketMessageSenderFactory
from framework.starter_websocket.session.websocket_session_manager import WebSocketSessionManager


class WebSocketStateKeys:
    """WebSocket 模块状态键"""

    MESSAGE_HANDLER = StateKey[WebSocketMessageHandler]("websocket_message_handler")
    MESSAGE_ROUTER = StateKey[WebSocketMessageRouter]("websocket_message_router")
    SESSION_MANAGER = StateKey[WebSocketSessionManager]("websocket_session_manager")
    GROUP_MANAGER = StateKey[WebSocketGroupManager]("websocket_group_manager")
    SENDER_FACTORY = StateKey[WebSocketMessageSenderFactory]("websocket_sender_factory")
