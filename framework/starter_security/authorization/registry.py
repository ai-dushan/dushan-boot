from framework.starter_di.decorators.components import framework


@framework
class AuthorizationRegistry:
    """授权注册表"""

    def __init__(self):
        self._permit_all: set[str] = set()
        self._authenticated: set[str] = set()
        self._roles: dict[str, list[str]] = {}
        self._permissions: dict[str, list[str]] = {}

    def permit_all(self, patterns: list[str]) -> "AuthorizationRegistry":
        """允许所有人访问"""
        self._permit_all.update(patterns)
        return self

    def authenticated(self, patterns: list[str]) -> "AuthorizationRegistry":
        """需要认证"""
        self._authenticated.update(patterns)
        return self

    def has_role(self, role: str, patterns: list[str]) -> "AuthorizationRegistry":
        """需要角色"""
        self._roles.setdefault(role, []).extend(patterns)
        return self

    def has_permission(self, permission: str, patterns: list[str]) -> "AuthorizationRegistry":
        """需要权限"""
        self._permissions.setdefault(permission, []).extend(patterns)
        return self

    def is_permit_all(self, path: str) -> bool:
        """检查是否免认证"""
        return any(path.startswith(p.rstrip("*")) for p in self._permit_all)

    def is_authenticated_required(self, path: str) -> bool:
        """检查是否需要认证"""
        return any(path.startswith(p.rstrip("*")) for p in self._authenticated)

    def get_required_roles(self, path: str) -> list[str]:
        """获取所需角色"""
        return [r for r, patterns in self._roles.items() if any(path.startswith(p.rstrip("*")) for p in patterns)]

    def get_required_permissions(self, path: str) -> list[str]:
        """获取所需权限"""
        return [
            p for p, patterns in self._permissions.items() if any(path.startswith(pat.rstrip("*")) for pat in patterns)
        ]
