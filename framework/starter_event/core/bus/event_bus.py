"""
事件总线 — 进程内发布/订阅。

职责：管理事件订阅和发布，支持优先级排序和事件过滤
依赖：HandlerInfo
被调用：EventStarter / API日志事件处理器
"""

import asyncio
from collections.abc import Awaitable, Callable
from typing import Any

from loguru import logger

from framework.starter_event.core.model.handler_info import HandlerInfo
from framework.starter_event.exception.event_error_code_constants import EventErrorCodeConstants
from framework.starter_event.exception.event_exception import EventException


class EventBus:
    """轻量级进程内事件总线"""

    def __init__(self):
        self._subscribers: dict[str, list[HandlerInfo]] = {}
        self._lock = asyncio.Lock()
        self._handler_chain_cache: dict[str, list[HandlerInfo]] = {}

    async def subscribe(
            self,
            event_type: str,
            handler: Callable[[Any], None] | Callable[[Any], Awaitable[None]],
            priority: int = 0,
            event_filter: Callable[[Any], bool] | None = None,
    ) -> None:
        """订阅事件"""
        if not event_type or not isinstance(event_type, str):
            raise EventException(
                error_code=EventErrorCodeConstants.EVENT_INVALID_HANDLER,
                msg=f"事件类型必须为非空字符串，当前: {type(event_type)}",
            )
        if handler is None or not callable(handler):
            raise EventException(
                error_code=EventErrorCodeConstants.EVENT_INVALID_HANDLER,
                msg=f"事件处理器必须为可调用对象，当前: {type(handler)}",
            )

        info = HandlerInfo(handler=handler, priority=priority, event_filter=event_filter)

        async with self._lock:
            if event_type not in self._subscribers:
                self._subscribers[event_type] = []

            if any(h.handler == handler for h in self._subscribers[event_type]):
                return

            self._subscribers[event_type].append(info)
            self._handler_chain_cache.pop(event_type, None)

        logger.debug(f"【EventBus】已订阅: {event_type} -> {info.qualname} (优先级={priority})")

    async def unsubscribe(self, event_type: str, handler: Callable) -> None:
        """取消订阅"""
        async with self._lock:
            if event_type not in self._subscribers:
                return
            self._subscribers[event_type] = [h for h in self._subscribers[event_type] if h.handler != handler]
            if not self._subscribers[event_type]:
                del self._subscribers[event_type]
            self._handler_chain_cache.pop(event_type, None)

    async def publish(self, event_type: str, event_data: Any = None) -> None:
        """发布事件"""
        if event_type not in self._subscribers:
            return

        handler_chain = self._get_handler_chain(event_type)
        failed_handlers: list[str] = []

        for info in handler_chain:
            if not info.should_handle(event_data):
                continue

            try:
                if info.is_async:
                    await info.handler(event_data)
                else:
                    info.handler(event_data)
            except EventException:
                raise
            except (TypeError, ValueError, RuntimeError, AttributeError) as e:
                logger.error(f"【EventBus】处理事件 {event_type} 失败, handler={info.qualname}: {e}")
                failed_handlers.append(info.qualname)

        if failed_handlers and len(failed_handlers) == len(handler_chain):
            raise EventException(
                error_code=EventErrorCodeConstants.EVENT_PUBLISH_FAILED,
                msg=f"事件 '{event_type}' 的所有处理器都执行失败: {', '.join(failed_handlers)}",
            )

    def get_subscribers(self, event_type: str | None = None) -> dict[str, list[HandlerInfo]]:
        """获取订阅者"""
        if event_type:
            return {event_type: list(self._subscribers.get(event_type, []))}
        return {k: list(v) for k, v in self._subscribers.items()}

    async def clear_all_subscriptions(self) -> None:
        """清空所有订阅"""
        async with self._lock:
            self._subscribers.clear()
            self._handler_chain_cache.clear()

    def _get_handler_chain(self, event_type: str) -> list[HandlerInfo]:
        """获取按优先级降序排列的 handler 链"""
        if event_type in self._handler_chain_cache:
            return self._handler_chain_cache[event_type]

        handlers = self._subscribers.get(event_type, [])
        sorted_handlers = sorted(handlers, key=lambda h: h.priority, reverse=True)
        self._handler_chain_cache[event_type] = sorted_handlers
        return sorted_handlers
