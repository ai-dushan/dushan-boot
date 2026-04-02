import asyncio
from collections.abc import Awaitable, Callable
from typing import Any


class HandlerInfo:
    """事件处理器注册信息"""

    __slots__ = ("handler", "priority", "event_filter", "_is_async")

    def __init__(
            self,
            handler: Callable[[Any], None] | Callable[[Any], Awaitable[None]],
            priority: int = 0,
            event_filter: Callable[[Any], bool] | None = None,
    ):
        self.handler = handler
        self.priority = priority
        self.event_filter = event_filter
        self._is_async = asyncio.iscoroutinefunction(handler)

    @property
    def is_async(self) -> bool:
        return self._is_async

    @property
    def qualname(self) -> str:
        return getattr(self.handler, "__qualname__", str(self.handler))

    def should_handle(self, event_data: Any) -> bool:
        """检查过滤器是否放行"""
        if self.event_filter is None:
            return True
        return self.event_filter(event_data)

    def __eq__(self, other):
        if isinstance(other, HandlerInfo):
            return self.handler == other.handler
        return NotImplemented

    def __hash__(self):
        return hash(id(self.handler))
