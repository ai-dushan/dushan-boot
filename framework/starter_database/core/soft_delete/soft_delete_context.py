"""逻辑删除上下文持有者。

通过 ContextVar 控制是否跳过 SoftDeleteFilter 的自动过滤。
与 TenantContextHolder 设计风格一致。
"""

from contextvars import ContextVar, Token

_ignore_var: ContextVar[bool] = ContextVar("soft_delete_ignore", default=False)


class SoftDeleteContext:
    """逻辑删除过滤上下文"""

    @staticmethod
    def is_ignore() -> bool:
        """是否忽略逻辑删除过滤"""
        return _ignore_var.get()

    @staticmethod
    def set_ignore(ignore: bool) -> Token:
        """设置忽略逻辑删除过滤标志"""
        return _ignore_var.set(ignore)

    @staticmethod
    def reset_ignore(token: Token) -> None:
        """重置忽略逻辑删除过滤标志"""
        if token is not None:
            _ignore_var.reset(token)
