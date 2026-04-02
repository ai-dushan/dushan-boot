import asyncio

from loguru import logger

from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject
from framework.starter_websocket.constant.websocket_constants import WebSocketConstants
from framework.starter_websocket.message.json_websocket_message import JsonWebSocketMessage
from framework.starter_websocket.session.websocket_session_manager import WebSocketSessionManager
from framework.starter_websocket.util.websocket_response_utils import WebSocketResponseUtils


@framework
class WebSocketGroupManager:
    """WebSocket 群组管理器"""

    session_manager: WebSocketSessionManager = Inject()
    response_utils: WebSocketResponseUtils = Inject()

    def __init__(self):
        self._groups: dict[str, dict] = {}
        self._user_groups: dict[str, set[str]] = {}

    def create_group(self, creator_id: str, name: str, metadata: dict | None = None) -> str:
        """创建群组"""
        from uuid import uuid4

        group_id = str(uuid4())
        self._groups[group_id] = {
            "name": name,
            "creator_id": creator_id,
            "members": {creator_id},
            "metadata": metadata or {},
        }

        if creator_id not in self._user_groups:
            self._user_groups[creator_id] = set()
        self._user_groups[creator_id].add(group_id)

        logger.info(f"{WebSocketConstants.LOG_PREFIX_GROUP} 创建群组: {group_id}, 创建者: {creator_id}")
        return group_id

    def add_to_group(self, user_id: str, group_id: str) -> bool:
        """将用户添加到群组"""
        if group_id not in self._groups:
            logger.warning(f"{WebSocketConstants.LOG_PREFIX_GROUP} 群组不存在: {group_id}")
            return False

        self._groups[group_id]["members"].add(user_id)
        if user_id not in self._user_groups:
            self._user_groups[user_id] = set()
        self._user_groups[user_id].add(group_id)

        logger.debug(f"{WebSocketConstants.LOG_PREFIX_GROUP} 用户 {user_id} 加入群组 {group_id}")
        return True

    def remove_from_group(self, user_id: str, group_id: str) -> bool:
        """将用户从群组移除"""
        if group_id not in self._groups:
            return False

        self._groups[group_id]["members"].discard(user_id)
        if user_id in self._user_groups:
            self._user_groups[user_id].discard(group_id)

        logger.debug(f"{WebSocketConstants.LOG_PREFIX_GROUP} 用户 {user_id} 离开群组 {group_id}")
        return True

    def delete_group(self, group_id: str) -> bool:
        """删除群组"""
        if group_id not in self._groups:
            return False

        members = self._groups[group_id]["members"]
        for user_id in members:
            if user_id in self._user_groups:
                self._user_groups[user_id].discard(group_id)

        del self._groups[group_id]
        logger.info(f"{WebSocketConstants.LOG_PREFIX_GROUP} 删除群组: {group_id}")
        return True

    def get_group_members(self, group_id: str) -> set[str]:
        """获取群组成员列表"""
        if group_id not in self._groups:
            return set()
        return self._groups[group_id]["members"].copy()

    def get_user_groups(self, user_id: str) -> set[str]:
        """获取用户所在的群组"""
        return self._user_groups.get(user_id, set()).copy()

    def get_group_info(self, group_id: str) -> dict | None:
        """获取群组信息"""
        return self._groups.get(group_id)

    def is_user_in_group(self, user_id: str, group_id: str) -> bool:
        """检查用户是否在群组中"""
        if group_id not in self._groups:
            return False
        return user_id in self._groups[group_id]["members"]

    async def broadcast_to_group(
            self, message: JsonWebSocketMessage, group_id: str, exclude_user_id: str | None = None
    ) -> int:
        """向群组广播消息（按成员查找会话，并发发送）"""
        if group_id not in self._groups:
            logger.warning(f"{WebSocketConstants.LOG_PREFIX_GROUP} 群组不存在: {group_id}")
            return 0

        members = self._groups[group_id]["members"]
        tasks = []

        for user_id_str in members:
            if exclude_user_id and user_id_str == exclude_user_id:
                continue
            try:
                uid = int(user_id_str)
            except (ValueError, TypeError):
                continue
            sessions = self.session_manager.get_sessions_by_user_id(uid)
            for websocket in sessions:
                tasks.append(self.response_utils.send_message(websocket, message))

        if not tasks:
            return 0

        results = await asyncio.gather(*tasks, return_exceptions=True)
        success_count = sum(1 for r in results if r is True)
        logger.debug(
            f"{WebSocketConstants.LOG_PREFIX_GROUP} 群消息发送到 {group_id}, 成功: {success_count}/{len(tasks)}"
        )
        return success_count

    def get_statistics(self) -> dict:
        """获取群组统计信息"""
        return {
            "total_groups": len(self._groups),
            "groups": {
                gid: {"name": info["name"], "member_count": len(info["members"])} for gid, info in self._groups.items()
            },
        }
