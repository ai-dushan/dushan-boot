import asyncio
import json

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from loguru import logger

from framework.starter_di.core.state.state_manager import register_state
from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject
from framework.starter_websocket.config.websocket_config_builder import WebSocketConfigBuilder
from framework.starter_websocket.constant.websocket_constants import WebSocketConstants
from framework.starter_websocket.consumer.abstract_websocket_message_consumer import AbstractWebSocketMessageConsumer
from framework.starter_websocket.exception.websocket_error_codes import WebSocketErrorCodes
from framework.starter_websocket.exception.websocket_exception import WebSocketException
from framework.starter_websocket.group.group_manager import WebSocketGroupManager
from framework.starter_websocket.handler.websocket_message_handler import WebSocketMessageHandler
from framework.starter_websocket.handler.websocket_message_router import WebSocketMessageRouter
from framework.starter_websocket.heartbeat.websocket_heartbeat_manager import WebSocketHeartbeatManager
from framework.starter_websocket.limiter.websocket_connection_limiter import WebSocketConnectionLimiter
from framework.starter_websocket.security.websocket_handshake_interceptor import WebSocketHandshakeInterceptor
from framework.starter_websocket.sender.websocket_message_sender_factory import WebSocketMessageSenderFactory
from framework.starter_websocket.state.websocket_state_keys import WebSocketStateKeys
from framework.starter_websocket.util.websocket_response_utils import WebSocketResponseUtils


@framework
class WebSocketStarter:
    """WebSocket 启动器"""

    message_handler: WebSocketMessageHandler = Inject()
    message_router: WebSocketMessageRouter = Inject()
    handshake_interceptor: WebSocketHandshakeInterceptor = Inject()
    group_manager: WebSocketGroupManager = Inject()
    sender_factory: WebSocketMessageSenderFactory = Inject()
    heartbeat_manager: WebSocketHeartbeatManager = Inject()
    connection_limiter: WebSocketConnectionLimiter = Inject()
    response_utils: WebSocketResponseUtils = Inject()

    def __init__(self):
        self._app: FastAPI | None = None
        self._consumer: AbstractWebSocketMessageConsumer | None = None

    async def initialize(self, app: FastAPI) -> None:
        """初始化 WebSocket 服务"""
        if not WebSocketConfigBuilder.is_enabled():
            logger.info(f"{WebSocketConstants.LOG_PREFIX_STARTER} WebSocket 服务未启用")
            return

        self._app = app
        logger.info(
            f"{WebSocketConstants.LOG_PREFIX_STARTER} 初始化 WebSocket 服务, 路径: {WebSocketConfigBuilder.get_path()}"
        )

        self.message_router.initialize()
        self._register_states()
        self._setup_endpoint()
        self._start_consumer()

        if WebSocketConfigBuilder.is_heartbeat_enabled():
            await self.heartbeat_manager.start(self.message_handler)

        logger.info(f"{WebSocketConstants.LOG_PREFIX_STARTER} WebSocket 服务初始化完成")

    def _register_states(self) -> None:
        """注册状态到状态管理器"""
        register_state(WebSocketStateKeys.MESSAGE_HANDLER, self.message_handler)
        register_state(WebSocketStateKeys.MESSAGE_ROUTER, self.message_router)
        register_state(WebSocketStateKeys.GROUP_MANAGER, self.group_manager)
        register_state(WebSocketStateKeys.SENDER_FACTORY, self.sender_factory)

    def _setup_endpoint(self) -> None:
        """设置 WebSocket 端点"""
        if not self._app:
            return

        path = WebSocketConfigBuilder.get_path()
        starter = self

        @self._app.websocket(path)
        async def websocket_endpoint(websocket: WebSocket):
            await starter._handle_connection(websocket)

    async def _handle_connection(self, websocket: WebSocket) -> None:
        """处理单个 WebSocket 连接的完整生命周期"""
        client_id = None
        try:
            await websocket.accept()
            logger.info(f"{WebSocketConstants.LOG_PREFIX_STARTER} 收到 WebSocket 连接请求")

            if WebSocketConfigBuilder.is_login_required():
                try:
                    await self.handshake_interceptor.intercept_handshake(websocket)
                except WebSocketException as e:
                    await self.response_utils.send_error(websocket, e.error_code, e.payload)
                    await websocket.close(code=WebSocketConstants.AUTH_FAILED_CLOSE_CODE)
                    return

            if not self.connection_limiter.check_limit(self.message_handler.session_manager, websocket):
                await self.response_utils.send_error(websocket, WebSocketErrorCodes.CONNECTION_LIMIT_EXCEEDED)
                await websocket.close(code=WebSocketConstants.CONNECTION_LIMIT_CLOSE_CODE)
                return

            client_id = await self.message_handler.connect(websocket)

            if WebSocketConfigBuilder.is_heartbeat_enabled():
                self.heartbeat_manager.record_activity(client_id)

            await self._receive_loop(websocket, client_id)

        except WebSocketDisconnect as e:
            logger.debug(f"{WebSocketConstants.LOG_PREFIX_STARTER} 连接断开: code={e.code}")
            if client_id:
                await self._cleanup_connection(websocket, client_id, e.code)

        except WebSocketException as e:
            logger.error(f"{WebSocketConstants.LOG_PREFIX_STARTER} WebSocket 异常: {e.msg}")
            if client_id:
                await self._cleanup_connection(websocket, client_id, e.error_code.code)

        except (ConnectionError, RuntimeError):
            logger.debug(f"{WebSocketConstants.LOG_PREFIX_STARTER} 连接异常关闭: {client_id}")
            if client_id:
                await self._cleanup_connection(websocket, client_id, WebSocketConstants.SERVER_ERROR_CLOSE_CODE)

        except Exception as e:
            logger.error(f"{WebSocketConstants.LOG_PREFIX_STARTER} 未捕获的异常: {e}")
            if client_id:
                await self._cleanup_connection(websocket, client_id, WebSocketConstants.SERVER_ERROR_CLOSE_CODE)

    async def _receive_loop(self, websocket: WebSocket, client_id: str) -> None:
        """消息接收循环"""
        from framework.starter_tenant.context.tenant_context_holder import TenantContextHolder

        heartbeat_enabled = WebSocketConfigBuilder.is_heartbeat_enabled()
        framework_utils = self.message_handler.framework_utils

        while True:
            data = await websocket.receive_text()

            if heartbeat_enabled:
                self.heartbeat_manager.record_activity(client_id)

            try:
                message = json.loads(data)
            except json.JSONDecodeError:
                await self.response_utils.send_error(websocket, WebSocketErrorCodes.MESSAGE_FORMAT_ERROR)
                continue

            logger.debug(
                f"{WebSocketConstants.LOG_PREFIX_HANDLER} 收到消息: {self.message_handler._format_log_message(message)}"
            )

            tenant_id = framework_utils.get_tenant_id(websocket)
            tenant_token = None
            try:
                if tenant_id is not None:
                    tenant_token = TenantContextHolder.set_tenant_id(tenant_id)

                await self.message_handler.process_message(websocket, client_id, message)
            finally:
                if tenant_token is not None:
                    TenantContextHolder.reset_tenant_id(tenant_token)

    async def _cleanup_connection(self, websocket: WebSocket, client_id: str, close_code: int) -> None:
        """清理断开的连接"""
        if WebSocketConfigBuilder.is_heartbeat_enabled():
            self.heartbeat_manager.remove_client(client_id)
        await self.message_handler.disconnect(websocket, client_id, close_code)

    def _start_consumer(self) -> None:
        """启动消息消费者（延迟加载）"""
        sender_type = WebSocketConfigBuilder.get_sender_type()

        if sender_type == "local":
            logger.info(f"{WebSocketConstants.LOG_PREFIX_STARTER} 使用本地发送器，无需启动消费者")
            return

        try:
            from framework.starter_di.starter.di_bootstrap import get_bean

            if sender_type == "redis":
                from framework.starter_websocket.consumer.redis_websocket_message_consumer import (
                    RedisWebSocketMessageConsumer,
                )

                self._consumer = get_bean(bean_type=RedisWebSocketMessageConsumer)
                self._consumer.start_consumer()
                logger.info(f"{WebSocketConstants.LOG_PREFIX_STARTER} Redis 消费者已启动")

            elif sender_type == "rabbitmq":
                from framework.starter_websocket.consumer.rabbitmq_websocket_message_consumer import (
                    RabbitMQWebSocketMessageConsumer,
                )

                self._consumer = get_bean(bean_type=RabbitMQWebSocketMessageConsumer)
                self._consumer.start_consumer()
                logger.info(f"{WebSocketConstants.LOG_PREFIX_STARTER} RabbitMQ 消费者已启动")

        except ImportError as e:
            logger.error(f"{WebSocketConstants.LOG_PREFIX_STARTER} 消费者依赖缺失: {e}")
        except Exception as e:
            logger.error(f"{WebSocketConstants.LOG_PREFIX_STARTER} 启动消费者失败: {e}")

    async def shutdown(self) -> None:
        """关闭 WebSocket 服务"""
        if not WebSocketConfigBuilder.is_enabled():
            return

        logger.info(f"{WebSocketConstants.LOG_PREFIX_STARTER} 正在关闭 WebSocket 服务...")

        if WebSocketConfigBuilder.is_heartbeat_enabled():
            await self.heartbeat_manager.stop()

        if self._consumer:
            self._consumer.stop_consumer()

        await asyncio.sleep(0.5)

        logger.info(f"{WebSocketConstants.LOG_PREFIX_STARTER} WebSocket 服务已关闭")
