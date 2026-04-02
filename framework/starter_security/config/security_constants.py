import re
from typing import Final


class SecurityConstants:
    """安全模块常量类"""

    # Token 相关
    AUTHORIZATION_BEARER: Final[str] = "Bearer "
    TOKEN_HEADER: Final[str] = "Authorization"
    TOKEN_PATTERN: Final[str] = r"^[a-zA-Z0-9-_]+$"
    TOKEN_COMPILED_PATTERN: Final[re.Pattern] = re.compile(TOKEN_PATTERN)

    # 错误消息
    ERR_USER_NOT_LOGIN: Final[str] = "用户未登录"
    ERR_INVALID_TOKEN: Final[str] = "无效的Token"
    ERR_TOKEN_EXPIRED: Final[str] = "Token已过期"
    ERR_PERMISSION_DENIED: Final[str] = "权限不足"

    # 日志前缀
    LOG_PREFIX_SECURITY: Final[str] = "[Security]"
    LOG_PREFIX_AUTH: Final[str] = "[Auth]"
    LOG_PREFIX_OAUTH2: Final[str] = "[OAuth2]"
