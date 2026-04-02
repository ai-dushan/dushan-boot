import threading

from fastapi import WebSocket
from loguru import logger

from framework.starter_di.decorators.components import framework
from framework.starter_websocket.constant.websocket_constants import WebSocketConstants


@framework
class WebSocketSessionManager:
    """WebSocket 会话管理器"""

    def __init__(self):
        self._id_sessions: dict[str, WebSocket] = {}
        self._session_info: dict[str, dict] = {}
        self._user_sessions: dict[int, dict[int, list[str]]] = {}
        self._tenant_sessions: dict[int, set[str]] = {}
        self._lock = threading.RLock()

    def add_session(
            self,
            websocket: WebSocket,
            client_id: str,
            user_id: int | None = None,
            user_type: int = 0,
            tenant_id: int | None = None,
    ) -> None:
        """添加会话"""
        with self._lock:
            self._id_sessions[client_id] = websocket
            self._session_info[client_id] = {"user_id": user_id, "user_type": user_type, "tenant_id": tenant_id}

            if user_id is not None:
                if user_type not in self._user_sessions:
                    self._user_sessions[user_type] = {}
                if user_id not in self._user_sessions[user_type]:
                    self._user_sessions[user_type][user_id] = []
                self._user_sessions[user_type][user_id].append(client_id)

            if tenant_id is not None:
                if tenant_id not in self._tenant_sessions:
                    self._tenant_sessions[tenant_id] = set()
                self._tenant_sessions[tenant_id].add(client_id)

            logger.debug(f"{WebSocketConstants.LOG_PREFIX_SESSION} 添加会话: {client_id}")

    def remove_session(self, client_id: str) -> WebSocket | None:
        """移除会话"""
        with self._lock:
            websocket = self._id_sessions.pop(client_id, None)
            if websocket is None:
                return None

            session_info = self._session_info.pop(client_id, {})
            user_id = session_info.get("user_id")
            user_type = session_info.get("user_type", 0)
            tenant_id = session_info.get("tenant_id")

            if user_id is not None and user_type in self._user_sessions:
                if user_id in self._user_sessions[user_type]:
                    if client_id in self._user_sessions[user_type][user_id]:
                        self._user_sessions[user_type][user_id].remove(client_id)
                    if not self._user_sessions[user_type][user_id]:
                        del self._user_sessions[user_type][user_id]

            if tenant_id is not None and tenant_id in self._tenant_sessions:
                self._tenant_sessions[tenant_id].discard(client_id)
                if not self._tenant_sessions[tenant_id]:
                    del self._tenant_sessions[tenant_id]

            logger.debug(f"{WebSocketConstants.LOG_PREFIX_SESSION} 移除会话: {client_id}")
            return websocket

    def get_session(self, client_id: str) -> WebSocket | None:
        """根据客户端ID获取会话"""
        return self._id_sessions.get(client_id)

    def get_session_info(self, client_id: str) -> dict | None:
        """获取会话信息"""
        return self._session_info.get(client_id)

    def get_user_sessions(self, user_type: int, user_id: int) -> list[WebSocket]:
        """获取指定用户类型和ID的所有会话"""
        with self._lock:
            client_ids = self._user_sessions.get(user_type, {}).get(user_id, [])
            return [self._id_sessions[cid] for cid in client_ids if cid in self._id_sessions]

    def get_sessions_by_user_id(self, user_id: int) -> list[WebSocket]:
        """根据用户ID获取所有会话（跨 user_type）"""
        with self._lock:
            result = []
            for user_type_map in self._user_sessions.values():
                client_ids = user_type_map.get(user_id, [])
                for cid in client_ids:
                    ws = self._id_sessions.get(cid)
                    if ws:
                        result.append(ws)
            return result

    def get_session_list(self, user_type: int | None = None, user_id: int | None = None) -> list[WebSocket]:
        """根据可选条件获取会话列表"""
        if user_type is not None and user_id is not None:
            return self.get_user_sessions(user_type, user_id)
        if user_id is not None:
            return self.get_sessions_by_user_id(user_id)
        if user_type is not None:
            with self._lock:
                result = []
                user_map = self._user_sessions.get(user_type, {})
                for client_ids in user_map.values():
                    for cid in client_ids:
                        ws = self._id_sessions.get(cid)
                        if ws:
                            result.append(ws)
                return result
        return list(self._id_sessions.values())

    def get_user_session_count(self, user_type: int, user_id: int) -> int:
        """获取指定用户的连接数"""
        with self._lock:
            return len(self._user_sessions.get(user_type, {}).get(user_id, []))

    def get_tenant_sessions(self, tenant_id: int) -> list[WebSocket]:
        """获取租户的所有会话"""
        with self._lock:
            client_ids = self._tenant_sessions.get(tenant_id, set())
            return [self._id_sessions[cid] for cid in client_ids if cid in self._id_sessions]

    def get_tenant_session_count(self, tenant_id: int) -> int:
        """获取指定租户的连接数"""
        with self._lock:
            return len(self._tenant_sessions.get(tenant_id, set()))

    def get_all_sessions(self) -> dict[str, WebSocket]:
        """获取所有会话"""
        return dict(self._id_sessions)

    def get_session_count(self) -> int:
        """获取会话总数"""
        return len(self._id_sessions)

    def clear_all_sessions(self) -> None:
        """清理所有会话"""
        with self._lock:
            self._id_sessions.clear()
            self._session_info.clear()
            self._user_sessions.clear()
            self._tenant_sessions.clear()
            logger.info(f"{WebSocketConstants.LOG_PREFIX_SESSION} 已清理所有会话")

    def get_statistics(self) -> dict:
        """获取会话统计信息"""
        with self._lock:
            return {
                "total_sessions": len(self._id_sessions),
                "total_tenants": len(self._tenant_sessions),
                "tenant_details": {tid: len(cids) for tid, cids in self._tenant_sessions.items()},
            }
