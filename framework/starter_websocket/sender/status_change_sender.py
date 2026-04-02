"""通用状态变更 WebSocket 推送器

职责：提供统一的「状态变更 → WebSocket 推送」底座，
任何 Service（不限模块）只需注入此类并调用 push() 即可实现实时状态推送。

前端配套：
    - status-change-handler 处理 type="status_change" 的 WebSocket 消息
    - useWsStatusSync() composable 订阅指定 task_type 并自动更新表格行

示例:
    class DocumentIndexServiceImpl:
        _status_sender: StatusChangeSender = Inject()

        async def index_document(self, ...):
            await self._status_sender.push(
                task_type="doc_index",
                entity_id=document.id,
                status_code=DocumentStatusEnum.PARSING.code,
                entity_name=document.name,
                parent_id=knowledge.id,
                terminal_codes={DocumentStatusEnum.COMPLETED.code},
                failure_codes={DocumentStatusEnum.FAILED.code},
            )
"""

from loguru import logger
from pydantic import BaseModel

from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject
from framework.starter_websocket.message.json_websocket_message import JsonWebSocketMessage
from framework.starter_websocket.sender.websocket_message_sender_factory import WebSocketMessageSenderFactory

# 独立的 WebSocket 消息类型 — 不绑定任何业务模块
WS_TYPE_STATUS_CHANGE = "status_change"


class StatusChangePayload(BaseModel):
    """通用状态变更 payload — 所有模块复用

    前端 status-change-handler 通过 task_type 字段分发到对应页面的回调。
    """

    # ---- handler 分发字段 ----
    event: str = "status_change"
    task_type: str  # 业务类型标识, 如 "doc_index" / "data_export" / "order_process"
    task_id: str  # 实体 ID 的字符串形式

    # ---- 状态字段 ----
    status: str  # "progress" | "success" | "failure"
    status_code: int = 0  # 后端枚举 code（前端直接更新行数据）

    # ---- 业务字段 ----
    entity_id: int = 0  # 实体 ID（数值型，前端匹配表格行）
    entity_name: str = ""  # 实体名称（前端弹窗显示用）
    parent_id: int | None = None  # 父级 ID（前端过滤当前页面的消息）
    extra: dict | None = None  # 扩展字段（业务自定义数据，如 chunk_count）


@framework
class StatusChangeSender:
    """通用状态变更推送器

    位于 framework 层，不依赖任何 module 层代码。
    可供 module_ai、module_system、module_infra 等所有模块使用。
    """

    _sender_factory: WebSocketMessageSenderFactory = Inject()

    async def push(
        self,
        *,
        user_type: int,
        user_id: int,
        task_type: str,
        entity_id: int,
        status_code: int,
        entity_name: str = "",
        parent_id: int | None = None,
        terminal_codes: set[int] | None = None,
        failure_codes: set[int] | None = None,
        extra: dict | None = None,
    ) -> None:
        """推送状态变更给指定用户

        Args:
            user_type: 用户类型
            user_id: 用户 ID
            task_type: 业务类型标识，前端通过 useWsStatusSync(task_type) 订阅
            entity_id: 业务实体 ID
            status_code: 后端状态枚举 code
            entity_name: 实体名称（显示用）
            parent_id: 父级 ID（前端过滤当前页面用）
            terminal_codes: 成功终态 code 集合，命中时 status="success"
            failure_codes: 失败终态 code 集合，命中时 status="failure"
            extra: 额外扩展数据（如 {"chunk_count": 18}）
        """
        await self._send(
            user_type=user_type,
            user_id=user_id,
            task_type=task_type,
            entity_id=entity_id,
            status_code=status_code,
            entity_name=entity_name,
            parent_id=parent_id,
            terminal_codes=terminal_codes,
            failure_codes=failure_codes,
            extra=extra,
        )

    async def _send(
        self,
        *,
        user_type: int,
        user_id: int,
        task_type: str,
        entity_id: int,
        status_code: int,
        entity_name: str,
        parent_id: int | None,
        terminal_codes: set[int] | None,
        failure_codes: set[int] | None,
        extra: dict | None,
    ) -> None:
        """构造 payload 并发送"""
        ws_status = self._resolve_status(status_code, terminal_codes, failure_codes)

        payload = StatusChangePayload(
            task_type=task_type,
            task_id=str(entity_id),
            status=ws_status,
            status_code=status_code,
            entity_id=entity_id,
            entity_name=entity_name,
            parent_id=parent_id,
            extra=extra,
        )

        message = JsonWebSocketMessage(
            type=WS_TYPE_STATUS_CHANGE,
            payload=payload.model_dump(exclude_none=True),
        )

        sender = self._sender_factory.get_sender()
        await sender.send_to_user(user_type, user_id, message)

        logger.debug(f"【StatusChangeSender】{task_type}: entity={entity_id}, status={ws_status}({status_code})")

    @staticmethod
    def _resolve_status(
        status_code: int,
        terminal_codes: set[int] | None,
        failure_codes: set[int] | None,
    ) -> str:
        """根据 code 推断 status 字符串"""
        if failure_codes and status_code in failure_codes:
            return "failure"
        if terminal_codes and status_code in terminal_codes:
            return "success"
        return "progress"
