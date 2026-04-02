import asyncio
import time
from collections.abc import Awaitable, Callable
from enum import Enum
from typing import Any

from loguru import logger

from framework.starter_cache.advanced.local.local_cache import LocalCache
from framework.starter_cache.advanced.tags.tag_manager import TagManager
from framework.starter_cache.exception.cache_error_code_constants import CacheErrorCodeConstants
from framework.starter_cache.exception.cache_exception import CacheOperationError
from framework.starter_cache.handler.cache_handler import CacheHandler
from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject


class WarmupPriority(Enum):
    """预热优先级"""

    HIGH = 1
    MEDIUM = 2
    LOW = 3


@framework
class CacheWarmer:
    """缓存预热器"""

    _cache_handler: CacheHandler = Inject()
    _local_cache: LocalCache = Inject()
    _tag_manager: TagManager = Inject()

    # 预热统计
    _stats = {"total_warmups": 0, "successful_warmups": 0, "failed_warmups": 0, "total_keys_warmed": 0}

    async def warmup(
            self,
            warmup_tasks: list[dict[str, Any]],
            concurrency: int = 10,
            retry_count: int = 2,
            retry_delay: float = 1.0,
            enable_local_cache: bool = True,
            progress_callback: Callable[[int, int], Awaitable[None]] | None = None,
    ) -> dict[str, Any]:
        """预热缓存"""
        if not warmup_tasks:
            logger.info("【CacheWarmer】没有预热任务需要执行")
            return self._create_empty_result()

        # 按优先级排序
        sorted_tasks = self._sort_tasks_by_priority(warmup_tasks)

        results = {
            "success": 0,
            "failed": 0,
            "total": len(sorted_tasks),
            "tasks": [],
            "start_time": None,
            "end_time": None,
            "duration_seconds": 0,
        }

        start_time = time.time()
        results["start_time"] = start_time

        # 创建信号量控制并发
        semaphore = asyncio.Semaphore(concurrency)

        # 进度计数器
        completed = 0
        total = len(sorted_tasks)

        async def warmup_task_wrapper(task: dict[str, Any]):
            nonlocal completed

            async with semaphore:
                result = await self._warmup_single_task(
                    task=task, retry_count=retry_count, retry_delay=retry_delay, enable_local_cache=enable_local_cache
                )

                # 更新结果
                if result["status"] == "success":
                    results["success"] += 1
                else:
                    results["failed"] += 1

                results["tasks"].append(result)

                # 更新进度
                completed += 1
                if progress_callback:
                    try:
                        await progress_callback(completed, total)
                    except Exception as e:
                        logger.warning(f"【CacheWarmer】进度回调失败: {e}")

                return result

        # 并发执行预热任务
        await asyncio.gather(*[warmup_task_wrapper(task) for task in sorted_tasks])

        end_time = time.time()
        results["end_time"] = end_time
        results["duration_seconds"] = end_time - start_time

        # 更新全局统计
        self._stats["total_warmups"] += 1
        self._stats["successful_warmups"] += results["success"]
        self._stats["failed_warmups"] += results["failed"]
        self._stats["total_keys_warmed"] += results["success"]

        logger.info(
            f"【CacheWarmer】缓存预热完成: 成功 {results['success']}, 失败 {results['failed']}, "
            f"总计 {results['total']}, 耗时 {results['duration_seconds']:.2f}s"
        )

        return results

    async def _warmup_single_task(
            self, task: dict[str, Any], retry_count: int, retry_delay: float, enable_local_cache: bool
    ) -> dict[str, Any]:
        """预热单个任务"""
        task_name = task.get("name", task.get("key", "unknown"))

        for attempt in range(retry_count + 1):
            try:
                loader = task.get("loader")
                prefix = task.get("prefix")
                key = task.get("key")
                ttl = task.get("ttl")
                tags = task.get("tags")

                if not loader:
                    raise CacheOperationError(
                        error_code=CacheErrorCodeConstants.CACHE_WARMUP_MISSING_LOADER,
                    )

                # 加载数据
                data = await loader()

                if data is None:
                    logger.warning(f"【CacheWarmer】预热任务 '{task_name}' 返回 None，跳过缓存")
                    return {"name": task_name, "status": "skipped", "reason": "data is None"}

                # 设置远程缓存
                if prefix and key:
                    success = await self._cache_handler.set_value(
                        prefix=prefix,
                        identifier=key,
                        value=data,
                        timeout=ttl,
                        cache_name="default",
                    )

                    if not success:
                        raise CacheOperationError(
                            error_code=CacheErrorCodeConstants.CACHE_OPERATION_FAILED,
                            msg=f"设置远程缓存失败: {prefix}:{key}",
                        )

                    if tags:
                        await self._tag_manager.add_tags_to_key(
                            prefix=prefix, cache_key=key, tags=tags, ttl=ttl
                        )

                # 同时设置本地缓存
                if enable_local_cache and key:
                    full_key = f"{prefix}:{key}" if prefix else key
                    await self._local_cache.set(full_key, data, ttl)

                logger.debug(f"【CacheWarmer】缓存预热成功: {task_name}")
                return {"name": task_name, "status": "success", "attempt": attempt + 1}
            except CacheOperationError as e:
                logger.error(
                    f"【CacheWarmer】缓存预热失败: {task_name}, 尝试 {attempt + 1}/{retry_count + 1}, 错误: {e}"
                )

                if attempt < retry_count:
                    await asyncio.sleep(retry_delay)
                else:
                    return {"name": task_name, "status": "failed", "error": str(e), "attempts": attempt + 1}
            except ValueError as e:
                logger.error(f"【CacheWarmer】参数错误: {task_name}, 错误: {e}")
                return {"name": task_name, "status": "failed", "error": str(e), "attempts": attempt + 1}
            except Exception as e:
                logger.error(
                    f"【CacheWarmer】缓存预热时发生未知错误: {task_name}, 尝试 {attempt + 1}/{retry_count + 1}, 错误: {e}"
                )

                if attempt < retry_count:
                    await asyncio.sleep(retry_delay)
                else:
                    return {"name": task_name, "status": "failed", "error": str(e), "attempts": attempt + 1}

        return {"name": task_name, "status": "failed", "error": "max retries exceeded"}

    def _sort_tasks_by_priority(self, tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """按优先级排序任务"""

        def get_priority(task: dict[str, Any]) -> int:
            priority = task.get("priority", WarmupPriority.MEDIUM)
            if isinstance(priority, WarmupPriority):
                return priority.value
            return WarmupPriority.MEDIUM.value

        return sorted(tasks, key=get_priority)

    def _create_empty_result(self) -> dict[str, Any]:
        """创建空结果"""
        return {
            "success": 0,
            "failed": 0,
            "total": 0,
            "tasks": [],
            "start_time": None,
            "end_time": None,
            "duration_seconds": 0,
        }

    async def warmup_from_config(self, config: dict[str, Any], concurrency: int = 10) -> dict[str, Any]:
        """从配置文件预热缓存"""
        loader_path = None
        tasks = config.get("tasks", [])

        # 动态导入 loader 函数
        warmup_tasks = []
        for task_config in tasks:
            try:
                loader_path = task_config.get("loader_path")
                if loader_path:
                    loader = self._import_loader(loader_path)
                    task_config["loader"] = loader
                    warmup_tasks.append(task_config)
            except Exception as e:
                logger.error(f"【CacheWarmer】导入 loader 失败: {loader_path}, 错误: {e}")

        return await self.warmup(warmup_tasks, concurrency=concurrency)

    def _import_loader(self, loader_path: str) -> Callable:
        """动态导入 loader 函数"""
        parts = loader_path.rsplit(".", 1)
        if len(parts) != 2:
            raise CacheOperationError(
                error_code=CacheErrorCodeConstants.CACHE_WARMUP_INVALID_LOADER,
                msg=f"无效的 loader 路径: {loader_path}",
            )

        module_path, func_name = parts

        import importlib

        module = importlib.import_module(module_path)
        return getattr(module, func_name)

    def get_stats(self) -> dict[str, Any]:
        """获取预热统计信息"""
        return {
            "total_warmups": self._stats["total_warmups"],
            "successful_warmups": self._stats["successful_warmups"],
            "failed_warmups": self._stats["failed_warmups"],
            "total_keys_warmed": self._stats["total_keys_warmed"],
            "success_rate": (
                self._stats["successful_warmups"] / self._stats["total_warmups"]
                if self._stats["total_warmups"] > 0
                else 0
            ),
        }

    def reset_stats(self):
        """重置预热统计"""
        self._stats = {"total_warmups": 0, "successful_warmups": 0, "failed_warmups": 0, "total_keys_warmed": 0}
