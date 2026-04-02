import threading
from functools import wraps

from loguru import logger

from framework.starter_cache.advanced.key_builder.key_builder import KeyBuilder
from framework.starter_cache.advanced.tags.tag_manager import TagManager
from framework.starter_cache.exception.cache_exception import CacheOperationError
from framework.starter_cache.handler.cache_handler import CacheHandler


class CacheEvict:
    """缓存失效装饰器"""

    _cache_handler_instance: CacheHandler | None = None
    _tag_manager_instance: TagManager | None = None

    @classmethod
    def _get_cache_handler(cls) -> CacheHandler:
        if cls._cache_handler_instance is None:
            from framework.starter_di.starter.di_bootstrap import get_bean

            cls._cache_handler_instance = get_bean(bean_type=CacheHandler)
        return cls._cache_handler_instance

    @classmethod
    def _get_tag_manager(cls) -> TagManager:
        if cls._tag_manager_instance is None:
            from framework.starter_di.starter.di_bootstrap import get_bean

            cls._tag_manager_instance = get_bean(bean_type=TagManager)
        return cls._tag_manager_instance

    # 失效统计
    _stats_lock = threading.Lock()
    _stats = {"invalidations": 0, "keys_deleted": 0, "errors": 0}

    @classmethod
    def invalidate(
            cls,
            key: str | None = None,
            tags: list[str] | None = None,
            tenant_aware: bool = False,
            all_entries: bool = False,
            prefix: str = "cacheable",
            async_invalidate: bool = False,
    ):
        """缓存失效装饰器"""

        def decorator(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                # 执行函数
                result = await func(*args, **kwargs)

                # 失效缓存
                if async_invalidate:
                    # 异步失效（不等待完成）
                    import asyncio

                    asyncio.create_task(
                        cls._do_invalidate(
                            key=key,
                            tags=tags,
                            tenant_aware=tenant_aware,
                            all_entries=all_entries,
                            prefix=prefix,
                            func=func,
                            args=args,
                            kwargs=kwargs,
                        )
                    )
                else:
                    # 同步失效
                    await cls._do_invalidate(
                        key=key,
                        tags=tags,
                        tenant_aware=tenant_aware,
                        all_entries=all_entries,
                        prefix=prefix,
                        func=func,
                        args=args,
                        kwargs=kwargs,
                    )

                return result

            return wrapper

        return decorator

    @classmethod
    async def _do_invalidate(
            cls,
            key: str | None,
            tags: list[str] | None,
            tenant_aware: bool,
            all_entries: bool,
            prefix: str,
            func,
            args: tuple,
            kwargs: dict,
    ):
        """执行缓存失效操作"""
        try:
            deleted_count = 0

            # 优先级：all_entries > tags > key
            if all_entries:
                # 失效所有条目（模糊匹配）
                deleted_count = await cls._invalidate_all_entries(prefix, tenant_aware)
                logger.debug(f"【CacheEvict】失效所有缓存条目（前缀: {prefix}）: {deleted_count} 个键")
            elif tags:
                # 根据标签失效
                deleted_count = await cls._invalidate_by_tags(tags, tenant_aware)
                logger.debug(f"【CacheEvict】根据标签失效缓存: {tags}, 失效数量: {deleted_count}")
            elif key:
                # 根据键失效
                deleted_count = await cls._invalidate_by_key(
                    key=key, prefix=prefix, tenant_aware=tenant_aware, func=func, args=args, kwargs=kwargs
                )
                logger.debug(f"【CacheEvict】根据键失效缓存: {key}, 失效数量: {deleted_count}")
            else:
                logger.warning("【CacheEvict】缓存失效装饰器未指定失效条件（key、tags 或 all_entries）")

            # 更新统计
            with cls._stats_lock:
                cls._stats["invalidations"] += 1
                cls._stats["keys_deleted"] += deleted_count
        except CacheOperationError as e:
            logger.error(f"【CacheEvict】失效缓存失败: {e}")
            with cls._stats_lock:
                cls._stats["errors"] += 1
        except ValueError as e:
            logger.error(f"【CacheEvict】参数错误: {e}")
            with cls._stats_lock:
                cls._stats["errors"] += 1
        except Exception as e:
            logger.error(f"【CacheEvict】失效缓存时发生未知错误: {e}")
            with cls._stats_lock:
                cls._stats["errors"] += 1

    @classmethod
    async def _invalidate_all_entries(cls, prefix: str, tenant_aware: bool) -> int:
        """失效所有条目"""
        try:
            return await cls._get_cache_handler().batch_delete(
                prefix=prefix, identifiers=None, fuzzy=True, cache_name="default", tenant_aware=tenant_aware
            )
        except CacheOperationError as e:
            logger.error(f"【CacheEvict】失效所有条目失败: {e}")
            return 0
        except Exception as e:
            logger.error(f"【CacheEvict】批量删除时发生未知错误: {e}")
            return 0

    @classmethod
    async def _invalidate_by_tags(cls, tags: list[str], tenant_aware: bool) -> int:
        """根据标签失效"""
        try:
            return await cls._get_tag_manager().invalidate_by_tags(tags, tenant_aware)
        except CacheOperationError as e:
            logger.error(f"【CacheEvict】根据标签失效失败: {e}")
            return 0
        except Exception as e:
            logger.error(f"【CacheEvict】标签失效时发生未知错误: {e}")
            return 0

    @classmethod
    async def _invalidate_by_key(
            cls, key: str, prefix: str, tenant_aware: bool, func, args: tuple, kwargs: dict
    ) -> int:
        """根据键失效"""
        try:
            # 构建缓存键
            cache_key = KeyBuilder.build_key_with_prefix(
                prefix=prefix, key_template=key, func=func, args=args, kwargs=kwargs
            )

            # 解析缓存键
            parts = cache_key.split(":", 1)
            if len(parts) != 2:
                logger.warning(f"【CacheEvict】缓存键格式不正确: {cache_key}")
                return 0

            cache_prefix, identifier = parts

            # 删除缓存
            return await cls._get_cache_handler().delete_key(
                prefix=cache_prefix, identifier=identifier, cache_name="default", tenant_aware=tenant_aware
            )
        except ValueError as e:
            logger.error(f"【CacheEvict】构建缓存键失败: {e}")
            return 0
        except CacheOperationError as e:
            logger.error(f"【CacheEvict】删除缓存键失败: {e}")
            return 0
        except Exception as e:
            logger.error(f"【CacheEvict】根据键失效时发生未知错误: {e}")
            return 0

    @classmethod
    def get_stats(cls) -> dict:
        """获取失效统计信息"""
        return {
            "invalidations": cls._stats["invalidations"],
            "keys_deleted": cls._stats["keys_deleted"],
            "errors": cls._stats["errors"],
            "avg_keys_per_invalidation": (
                cls._stats["keys_deleted"] / cls._stats["invalidations"] if cls._stats["invalidations"] > 0 else 0
            ),
        }

    @classmethod
    def reset_stats(cls):
        """重置失效统计"""
        with cls._stats_lock:
            cls._stats["invalidations"] = 0
            cls._stats["keys_deleted"] = 0
            cls._stats["errors"] = 0


# 创建便捷函数
invalidate = CacheEvict.invalidate
