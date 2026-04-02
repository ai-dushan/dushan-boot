import functools
from typing import Any, Callable

from loguru import logger

from framework.starter_database.core.session.provider import SessionProvider
from framework.starter_di.core.container.container_utils import get_application_context

_session_provider: SessionProvider | None = None


def _get_session_provider() -> SessionProvider | None:
    global _session_provider
    if _session_provider is None:
        app_context = get_application_context()
        _session_provider = app_context.get_bean(bean_type=SessionProvider)
    return _session_provider


def transactional(func: Callable) -> Callable:
    """事务装饰器，自动开启事务上下文，支持嵌套"""

    @functools.wraps(func)
    async def wrapper(*args, **kwargs) -> Any:
        session_provider = _get_session_provider()

        if not session_provider:
            logger.warning(f"【transactional】SessionProvider not found, executing {func.__name__} without transaction")
            return await func(*args, **kwargs)

        async with session_provider.transactional_session():
            return await func(*args, **kwargs)

    return wrapper
