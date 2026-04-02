"""
异步工具类
=========
Role: Semaphore 并发控制 + Fire-and-forget 后台任务
Deps: starter_di / TransactionManager
Called-by: Service 层异步操作
"""

import asyncio
from collections.abc import Awaitable
from typing import Any, TypeVar

from framework.starter_di.decorators.components import util

T = TypeVar("T")


@util
class AsyncioUtils:
    """异步工具类"""

    @staticmethod
    async def gather_with_concurrency(limit: int, *tasks: Awaitable[T]) -> list[T]:
        """限制并发数量的异步任务收集器"""
        semaphore = asyncio.Semaphore(limit)

        async def _sem_task(task: Awaitable[T]) -> T:
            async with semaphore:
                return await task

        results = await asyncio.gather(*(_sem_task(task) for task in tasks))
        return list(results)

    @staticmethod
    def run_async_task(coro: Awaitable[Any], *, clean_context: bool = False) -> None:
        """运行后台异步任务（Fire-and-forget）

        创建的子 Task 自动继承当前所有 ContextVar（包括 TenantContextHolder 等），
        并附带异常兜底回调，防止后台任务异常被静默丢弃。

        Args:
            coro: 要执行的协程
            clean_context: 是否隔离 DB session。True 时通过 copy_context() 拷贝
                           当前上下文，然后仅将 TransactionManager session 置为 None，
                           使子 Task 使用独立的数据库连接。其他 ContextVar（如
                           TenantContextHolder、AiExecutionContext）保持继承。
        """
        loop = asyncio.get_running_loop()

        ctx = None
        if clean_context:
            from contextvars import copy_context

            from framework.starter_database.core.transaction.transaction_manager import (
                TransactionManager,
            )

            ctx = copy_context()
            ctx.run(TransactionManager._current_session.set, None)

        task = loop.create_task(coro, context=ctx)
        task.add_done_callback(AsyncioUtils._handle_task_result)

    @staticmethod
    def _handle_task_result(task: asyncio.Task) -> None:
        """处理任务结果，记录异常"""
        try:
            task.result()
        except asyncio.CancelledError:
            pass
        except Exception as e:
            from loguru import logger

            logger.error(f"后台异步任务执行异常: {e}")
