import contextvars

from fastapi import Request

_current_request: contextvars.ContextVar[Request | None] = contextvars.ContextVar("current_request", default=None)


class RequestContext:
    """请求上下文管理器"""

    @staticmethod
    def set(request: Request) -> contextvars.Token:
        """设置当前请求对象到上下文"""
        return _current_request.set(request)

    @staticmethod
    def get() -> Request | None:
        """从上下文获取当前请求对象"""
        return _current_request.get()

    @staticmethod
    def reset(token: contextvars.Token) -> None:
        """重置上下文到指定令牌状态"""
        _current_request.reset(token)

    @staticmethod
    def clear() -> None:
        """清除当前上下文中的请求对象"""
        _current_request.set(None)
