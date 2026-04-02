from typing import Protocol, runtime_checkable


@runtime_checkable
class PermissionServiceProvider(Protocol):
    """SPI接口：权限/角色校验服务协议"""

    async def has_any_permissions(self, user_id: int, *permissions: str) -> bool:
        """检查是否拥有任一权限"""
        ...

    async def has_any_roles(self, user_id: int, *roles: str) -> bool:
        """检查是否拥有任一角色"""
        ...
