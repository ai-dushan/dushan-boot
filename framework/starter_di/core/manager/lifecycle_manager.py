import inspect
import weakref
from typing import Any

from loguru import logger

from framework.starter_di.exception.di_error_code_constants import DiErrorCodeConstants
from framework.starter_di.exception.di_exception import DiLifecycleException


class LifecycleManager:
    """组件生命周期管理器"""

    def __init__(self, *, allow_async_post_construct: bool = False):
        self._allow_async_post_construct = allow_async_post_construct
        self._initialized_instances: weakref.WeakSet[Any] = weakref.WeakSet()
        self._destroyed_instances: weakref.WeakSet[Any] = weakref.WeakSet()
        self._initializing_instances: weakref.WeakSet[Any] = weakref.WeakSet()
        self._initialized_instances_list: list[Any] = []
        self._pending_instances: dict[int, Any] = {}
        self._lifecycle_disabled = True

    @property
    def is_enabled(self) -> bool:
        return not self._lifecycle_disabled

    def enable(self):
        """启用生命周期管理"""
        self._lifecycle_disabled = False
        logger.info("【LifecycleManager】生命周期管理已启用")

    def disable(self):
        """禁用生命周期管理"""
        self._lifecycle_disabled = True
        logger.info("【LifecycleManager】生命周期管理已禁用")

    def post_construct(self, instance: Any):
        """执行组件的初始化后处理"""
        if self._lifecycle_disabled:
            logger.debug(f"【LifecycleManager】生命周期已禁用，跳过 {instance.__class__.__name__} 的 post_construct")
            if instance not in self._initialized_instances:
                self._initialized_instances.add(instance)
                self._initialized_instances_list.append(instance)
            return

        if instance in self._initialized_instances:
            return

        if instance in self._initializing_instances:
            logger.debug(
                f"【LifecycleManager】检测到循环依赖，跳过本次 {instance.__class__.__name__} 的 post_construct"
            )
            self._pending_instances[id(instance)] = instance
            return

        try:
            self._initializing_instances.add(instance)

            if hasattr(instance, "post_construct"):
                try:
                    method = getattr(instance, "post_construct")
                except Exception:
                    method = None
                if callable(method):
                    logger.debug(f"【LifecycleManager】执行 {instance.__class__.__name__} 的 post_construct")
                    method()

            for method_name, func in inspect.getmembers(type(instance), predicate=inspect.isfunction):
                if hasattr(func, "__post_construct__") and getattr(func, "__post_construct__"):
                    logger.debug(f"【LifecycleManager】执行 {instance.__class__.__name__}.{method_name}()")

                    try:
                        bound_method = getattr(instance, method_name)
                    except Exception:
                        continue

                    if inspect.iscoroutinefunction(bound_method):
                        if not self._allow_async_post_construct:
                            raise DiLifecycleException(
                                error_code=DiErrorCodeConstants.DI_ASYNC_POST_CONSTRUCT,
                                msg=f"{instance.__class__.__name__}.{method_name} 标记了 __post_construct__，但它是 async。"
                                    f"请将异步初始化放到 FastAPI startup 阶段或组件显式 initialize() 阶段。",
                            )
                        else:
                            logger.warning(
                                f"【LifecycleManager】{instance.__class__.__name__}.{method_name} 是异步方法，"
                                f"但在同步上下文中调用，可能导致问题。"
                            )
                    bound_method()

            if instance not in self._initialized_instances:
                self._initialized_instances.add(instance)
                self._initialized_instances_list.append(instance)

        except Exception:
            logger.error(f"【LifecycleManager】{instance.__class__.__name__} 的 post_construct 执行失败")
            raise
        finally:
            self._initializing_instances.discard(instance)
            self.process_pending()

    async def pre_destroy(self, instance: Any):
        """执行组件的销毁前处理"""
        if self._lifecycle_disabled:
            logger.debug(f"【LifecycleManager】生命周期已禁用，跳过 {instance.__class__.__name__} 的 pre_destroy")
            self._destroyed_instances.add(instance)
            return

        if instance in self._destroyed_instances:
            return

        try:
            if hasattr(instance, "pre_destroy") and callable(getattr(instance, "pre_destroy")):
                logger.debug(f"【LifecycleManager】执行 {instance.__class__.__name__} 的 pre_destroy")
                method = instance.pre_destroy
                if inspect.iscoroutinefunction(method):
                    await method()
                else:
                    method()

            for method_name, func in inspect.getmembers(type(instance), predicate=inspect.isfunction):
                if hasattr(func, "__pre_destroy__") and getattr(func, "__pre_destroy__"):
                    logger.debug(f"【LifecycleManager】执行 {instance.__class__.__name__}.{method_name} (@pre_destroy)")
                    try:
                        bound_method = getattr(instance, method_name)
                    except Exception:
                        continue
                    if inspect.iscoroutinefunction(bound_method):
                        await bound_method()
                    else:
                        bound_method()

            self._destroyed_instances.add(instance)

        except Exception:
            logger.error(f"【LifecycleManager】{instance.__class__.__name__} 的 pre_destroy 执行失败")

    async def shutdown_all(self):
        """销毁所有已初始化的实例"""
        if self._lifecycle_disabled:
            logger.info("【LifecycleManager】生命周期已禁用，跳过所有组件销毁")
            return

        logger.info("【LifecycleManager】开始销毁所有组件...")
        for instance in list(self._initialized_instances_list):
            if instance not in self._destroyed_instances:
                await self.pre_destroy(instance)
        logger.info("【LifecycleManager】所有组件销毁完成")

        self._initialized_instances.clear()
        self._initialized_instances_list.clear()
        self._destroyed_instances.clear()
        self._initializing_instances.clear()
        self._pending_instances.clear()

    def process_pending(self):
        """处理延迟执行的 post_construct 实例"""
        if self._lifecycle_disabled or not self._pending_instances:
            return
        pending_items = list(self._pending_instances.items())
        for obj_id, inst in pending_items:
            if (inst not in self._initializing_instances) and (inst not in self._initialized_instances):
                self._pending_instances.pop(obj_id, None)
                try:
                    self.post_construct(inst)
                except Exception:
                    pass


def PostConstruct(method):
    """标记方法为初始化后回调"""
    method.__post_construct__ = True
    return method


def PreDestroy(method):
    """标记方法为销毁前回调"""
    method.__pre_destroy__ = True
    return method
