import contextvars

_current_request_body: contextvars.ContextVar[bytes | None] = contextvars.ContextVar(
    "current_request_body", default=None
)


class RequestBodyContext:
    """请求体上下文管理器"""

    @staticmethod
    def set(body: bytes) -> contextvars.Token:
        """设置当前请求体到上下文"""
        return _current_request_body.set(body)

    @staticmethod
    def get() -> bytes:
        """从上下文获取当前请求体"""
        body = _current_request_body.get()
        return body if body is not None else b""

    @staticmethod
    def reset(token: contextvars.Token) -> None:
        """重置上下文到指定令牌状态"""
        _current_request_body.reset(token)

    @staticmethod
    def clear() -> None:
        """清除当前上下文中的请求体"""
        _current_request_body.set(None)
