from typing import Protocol, runtime_checkable

from framework.starter_security.authorization.registry import AuthorizationRegistry


@runtime_checkable
class AuthorizationCustomizer(Protocol):
    """授权定制器协议接口 - 由各模块实现"""

    def customize(self, registry: AuthorizationRegistry) -> None:
        """自定义授权规则"""
        ...

    def get_order(self) -> int:
        """优先级(越小越高)"""
        ...
