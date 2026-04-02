"""包含已删除数据装饰器。

在函数执行期间临时关闭 SoftDeleteFilter 的自动过滤，
允许查询已逻辑删除的数据。设计风格与 @TenantIgnore 一致。

用法::

    @IncludeDeleted
    async def get_all_including_deleted(self):
        return await self.mapper.select_list()
"""

import asyncio
import functools
from collections.abc import Callable
from typing import TypeVar

from framework.starter_database.core.soft_delete.soft_delete_context import SoftDeleteContext

T = TypeVar("T")


def IncludeDeleted(func: Callable[..., T]) -> Callable[..., T]:
    """在函数执行期间忽略逻辑删除过滤"""
    if asyncio.iscoroutinefunction(func):

        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs) -> T:
            token = SoftDeleteContext.set_ignore(True)
            try:
                return await func(*args, **kwargs)
            finally:
                SoftDeleteContext.reset_ignore(token)

        return async_wrapper
    else:

        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs) -> T:
            token = SoftDeleteContext.set_ignore(True)
            try:
                return func(*args, **kwargs)
            finally:
                SoftDeleteContext.reset_ignore(token)

        return sync_wrapper
