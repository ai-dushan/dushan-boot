import threading
import types
from collections.abc import Callable
from functools import wraps
from typing import Any, Union, get_args, get_origin, get_type_hints

from loguru import logger

from framework.starter_cache.advanced.key_builder.key_builder import KeyBuilder
from framework.starter_cache.advanced.tags.tag_manager import TagManager
from framework.starter_cache.exception.cache_exception import CacheLockError, CacheOperationError
from framework.starter_cache.handler.cache_handler import CacheHandler
from framework.starter_cache.lock.distributed_lock import DistributedLock


class Cacheable:
    """缓存装饰器"""

    _cache_handler_instance: CacheHandler | None = None
    _distributed_lock_instance: DistributedLock | None = None
    _tag_manager_instance: TagManager | None = None

    @classmethod
    def _get_cache_handler(cls) -> CacheHandler:
        if cls._cache_handler_instance is None:
            from framework.starter_di.starter.di_bootstrap import get_bean

            cls._cache_handler_instance = get_bean(bean_type=CacheHandler)
        return cls._cache_handler_instance

    @classmethod
    def _get_distributed_lock(cls) -> DistributedLock:
        if cls._distributed_lock_instance is None:
            from framework.starter_di.starter.di_bootstrap import get_bean

            cls._distributed_lock_instance = get_bean(bean_type=DistributedLock)
        return cls._distributed_lock_instance

    @classmethod
    def _get_tag_manager(cls) -> TagManager:
        if cls._tag_manager_instance is None:
            from framework.starter_di.starter.di_bootstrap import get_bean

            cls._tag_manager_instance = get_bean(bean_type=TagManager)
        return cls._tag_manager_instance

    # 缓存统计
    _stats_lock = threading.Lock()
    _stats = {"hits": 0, "misses": 0, "errors": 0}

    @classmethod
    def cache(
            cls,
            ttl: int | None = None,
            key: str | None = None,
            tags: list[str] | None = None,
            condition: Callable | None = None,
            unless: Callable | None = None,
            tenant_aware: bool = False,
            use_lock: bool = True,
            lock_timeout: int = 10,
            lock_wait_timeout: float = 0.5,
            prefix: str = "cacheable",
    ):
        """缓存装饰器"""

        def decorator(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                # 检查缓存前置条件
                if condition and not cls._evaluate_condition(condition, args, kwargs):
                    with cls._stats_lock:
                        cls._stats["misses"] += 1
                    return await func(*args, **kwargs)

                # 构建缓存键
                try:
                    cache_key = KeyBuilder.build_key_with_prefix(
                        prefix=prefix, key_template=key, func=func, args=args, kwargs=kwargs
                    )
                    # 解析 tags 中的模板占位符
                    resolved_tags = None
                    if tags:
                        param_names = list(KeyBuilder.extract_param_names(func, skip_self=False))
                        resolved_tags = [
                            KeyBuilder.build_key(tag_template, args, kwargs, param_names, skip_self=True)
                            if KeyBuilder.PLACEHOLDER_PATTERN.search(tag_template)
                            else tag_template
                            for tag_template in tags
                        ]
                except ValueError as e:
                    with cls._stats_lock:
                        cls._stats["errors"] += 1
                    return await func(*args, **kwargs)
                except Exception as e:
                    logger.error(f"构建键时发生未知错误: {e}")
                    with cls._stats_lock:
                        cls._stats["errors"] += 1
                    return await func(*args, **kwargs)

                # 尝试从缓存获取
                cached_value = await cls._get_from_cache(cache_key, tenant_aware)
                if cached_value is not None:
                    with cls._stats_lock:
                        cls._stats["hits"] += 1
                    return cls._restore_type(cached_value, func)

                with cls._stats_lock:
                    cls._stats["misses"] += 1

                # 使用分布式锁防止缓存击穿
                if use_lock:
                    return await cls._get_with_lock(
                        func=func,
                        args=args,
                        kwargs=kwargs,
                        cache_key=cache_key,
                        ttl=ttl,
                        tags=resolved_tags,
                        unless=unless,
                        tenant_aware=tenant_aware,
                        lock_timeout=lock_timeout,
                        lock_wait_timeout=lock_wait_timeout,
                        prefix=prefix,
                    )
                else:
                    return await cls._get_without_lock(
                        func=func,
                        args=args,
                        kwargs=kwargs,
                        cache_key=cache_key,
                        ttl=ttl,
                        tags=resolved_tags,
                        unless=unless,
                        tenant_aware=tenant_aware,
                        prefix=prefix,
                    )

            return wrapper

        return decorator

    @classmethod
    def _restore_type(cls, value: Any, func: Callable) -> Any:
        """根据函数返回类型注解恢复缓存反序列化后丢失的类型信息"""
        try:
            hints = get_type_hints(func)
            return_type = hints.get("return")
            if return_type is None:
                return value
            return cls._convert_value(value, return_type)
        except Exception:
            return value

    @classmethod
    def _convert_value(cls, value: Any, target_type: Any) -> Any:
        """将值转换为目标类型"""
        from pydantic import BaseModel

        origin = get_origin(target_type)
        args = get_args(target_type)

        if origin is Union or isinstance(target_type, types.UnionType):
            non_none_types = [t for t in args if t is not type(None)]
            if len(non_none_types) == 1:
                return cls._convert_value(value, non_none_types[0])
            return value

        if isinstance(value, dict) and origin is None and isinstance(target_type, type):
            if issubclass(target_type, BaseModel):
                return target_type(**value)
            if hasattr(target_type, "__table__"):
                # SQLAlchemy 模型：只传入表列中存在的字段
                col_keys = {col.key for col in target_type.__table__.columns}
                filtered = {k: v for k, v in value.items() if k in col_keys}
                return target_type(**filtered)
            return value

        if isinstance(value, list):
            item_type = args[0] if args else None
            if origin is set or (isinstance(target_type, type) and issubclass(target_type, set)):
                if item_type and isinstance(item_type, type):
                    return {item_type(item) for item in value}
                return set(value)
            if origin is frozenset:
                return frozenset(value)
            if origin is tuple:
                return tuple(value)
            # list[BaseModel] 或 list[SQLAlchemy Model]
            if origin is list and item_type and isinstance(item_type, type):
                if issubclass(item_type, BaseModel):
                    return [item_type(**item) if isinstance(item, dict) else item for item in value]
                if hasattr(item_type, "__table__"):
                    col_keys = {col.key for col in item_type.__table__.columns}
                    return [
                        item_type(**{k: v for k, v in item.items() if k in col_keys})
                        if isinstance(item, dict)
                        else item
                        for item in value
                    ]
            return value

        return value

    @classmethod
    async def _get_from_cache(cls, cache_key: str, tenant_aware: bool) -> Any | None:
        """从缓存获取值"""
        try:
            # 解析缓存键，提取 prefix 和 identifier
            parts = cache_key.split(":", 1)
            if len(parts) != 2:
                logger.warning(f"缓存键格式不正确: {cache_key}")
                return None

            prefix, identifier = parts

            return await cls._get_cache_handler().get_value(
                prefix=prefix, identifier=identifier, cache_name="default", tenant_aware=tenant_aware
            )
        except CacheOperationError as e:
            logger.error(f"从缓存获取值失败: {e}")
            with cls._stats_lock:
                cls._stats["errors"] += 1
            return None
        except Exception as e:
            logger.error(f"获取缓存时发生未知错误: {e}")
            with cls._stats_lock:
                cls._stats["errors"] += 1
            return None

    @classmethod
    async def _set_to_cache(
            cls, cache_key: str, value: Any, ttl: int | None, tags: list[str] | None, tenant_aware: bool, prefix: str
    ) -> bool:
        """设置缓存值"""
        try:
            # 解析缓存键
            parts = cache_key.split(":", 1)
            if len(parts) != 2:
                logger.warning(f"缓存键格式不正确: {cache_key}")
                return False

            cache_prefix, identifier = parts

            # 设置缓存
            success = await cls._get_cache_handler().set_value(
                prefix=cache_prefix,
                identifier=identifier,
                value=value,
                timeout=ttl,
                cache_name="default",
                tenant_aware=tenant_aware,
            )

            # 保存标签关系
            if success and tags:
                await cls._get_tag_manager().add_tags_to_key(
                    prefix=cache_prefix, cache_key=identifier, tags=tags, tenant_aware=tenant_aware, ttl=ttl
                )

            return success
        except CacheOperationError as e:
            logger.error(f"设置缓存值失败: {e}")
            with cls._stats_lock:
                cls._stats["errors"] += 1
            return False
        except Exception as e:
            logger.error(f"设置缓存时发生未知错误: {e}")
            with cls._stats_lock:
                cls._stats["errors"] += 1
            return False

    @classmethod
    async def _get_with_lock(
            cls,
            func: Callable,
            args: tuple,
            kwargs: dict,
            cache_key: str,
            ttl: int | None,
            tags: list[str] | None,
            unless: Callable | None,
            tenant_aware: bool,
            lock_timeout: int,
            lock_wait_timeout: float,
            prefix: str,
    ) -> Any:
        """使用分布式锁获取数据"""
        lock_name = f"cache_lock:{cache_key}"

        try:
            async with cls._get_distributed_lock().with_lock(
                    lock_name, timeout=lock_timeout, wait_timeout=lock_wait_timeout
            ):
                # 双重检查
                cached_value = await cls._get_from_cache(cache_key, tenant_aware)
                if cached_value is not None:
                    return cls._restore_type(cached_value, func)

                # 执行函数并缓存结果
                result = await func(*args, **kwargs)

                # 检查是否应该缓存
                if cls._should_cache(result, unless, args, kwargs):
                    await cls._set_to_cache(
                        cache_key=cache_key, value=result, ttl=ttl, tags=tags, tenant_aware=tenant_aware, prefix=prefix
                    )

                return result
        except RuntimeError as e:
            logger.warning(f"获取缓存锁失败: {lock_name}, 错误: {e}")
            return await func(*args, **kwargs)
        except CacheLockError as e:
            logger.error(f"分布式锁错误: {e}")
            with cls._stats_lock:
                cls._stats["errors"] += 1
            return await func(*args, **kwargs)
        except Exception as e:
            logger.error(f"使用锁获取数据时发生未知错误: {e}")
            with cls._stats_lock:
                cls._stats["errors"] += 1
            return await func(*args, **kwargs)

    @classmethod
    async def _get_without_lock(
            cls,
            func: Callable,
            args: tuple,
            kwargs: dict,
            cache_key: str,
            ttl: int | None,
            tags: list[str] | None,
            unless: Callable | None,
            tenant_aware: bool,
            prefix: str,
    ) -> Any:
        """不使用锁获取数据"""
        try:
            # 执行函数
            result = await func(*args, **kwargs)

            # 检查是否应该缓存
            if cls._should_cache(result, unless, args, kwargs):
                await cls._set_to_cache(
                    cache_key=cache_key, value=result, ttl=ttl, tags=tags, tenant_aware=tenant_aware, prefix=prefix
                )

            return result
        except Exception as e:
            logger.error(f"获取数据失败: {e}")
            with cls._stats_lock:
                cls._stats["errors"] += 1
            raise

    @staticmethod
    def _evaluate_condition(condition: Callable, args: tuple, kwargs: dict) -> bool:
        """评估缓存条件"""
        try:
            return condition(*args, **kwargs)
        except Exception as e:
            logger.warning(f"评估缓存条件失败: {e}")
            return False

    @staticmethod
    def _should_cache(result: Any, unless: Callable | None, args: tuple, kwargs: dict) -> bool:
        """检查是否应该缓存结果"""
        # 结果为 None 时不缓存
        if result is None:
            return False

        # 检查 unless 条件
        if unless:
            try:
                if unless(result, *args, **kwargs):
                    return False
            except Exception as e:
                logger.warning(f"评估 unless 条件失败: {e}")

        return True

    @classmethod
    def get_stats(cls) -> dict:
        """获取缓存统计信息"""
        total = cls._stats["hits"] + cls._stats["misses"]
        hit_rate = cls._stats["hits"] / total if total > 0 else 0

        return {
            "hits": cls._stats["hits"],
            "misses": cls._stats["misses"],
            "errors": cls._stats["errors"],
            "total": total,
            "hit_rate": hit_rate,
        }

    @classmethod
    def reset_stats(cls):
        """重置缓存统计"""
        with cls._stats_lock:
            cls._stats["hits"] = 0
            cls._stats["misses"] = 0
            cls._stats["errors"] = 0


# 便捷函数
cache = Cacheable.cache
