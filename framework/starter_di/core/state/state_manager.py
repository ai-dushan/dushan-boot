import asyncio
from collections.abc import Callable
from typing import Any, TypeVar

from loguru import logger

from framework.starter_di.core.state.state_key import StateKey
from framework.starter_di.core.state.state_metadata import StateMetadata
from framework.starter_di.decorators.components import framework
from framework.starter_di.enum.state_type import StateType
from framework.starter_di.exception.di_exception import DiContainerException, DiInjectionException

T = TypeVar("T")


@framework
class StateManager:
    """状态管理器"""

    def __init__(self):
        self._states: dict[str, Any] = {}
        self._state_metadata: dict[str, StateMetadata] = {}
        self._startup_hooks: list[Callable] = []
        self._shutdown_hooks: list[Callable] = []
        self._state_listeners: dict[str, list[Callable]] = {}
        self._initialized = False
        self._shutting_down = False

        logger.info("【StateManager】状态管理器已创建")

    async def initialize(self) -> None:
        """初始化状态管理器"""
        if self._initialized:
            return

        logger.info("【StateManager】开始初始化状态管理器...")
        await self._execute_startup_hooks()
        self._initialized = True
        logger.info("【StateManager】状态管理器初始化完成")

    def register_state(self, key: StateKey[T], instance: T) -> None:
        """注册状态"""
        import time

        key_str = str(key)
        self._states[key_str] = instance

        current_time = time.time()
        if key_str in self._state_metadata:
            self._state_metadata[key_str].instance = instance
            self._state_metadata[key_str].updated_at = current_time
        else:
            self._state_metadata[key_str] = StateMetadata(
                key=key_str,
                state_type=key.state_type if hasattr(key, "state_type") else StateType.CUSTOM,
                instance=instance,
                created_at=current_time,
                updated_at=current_time,
            )

        self._notify_state_change(key_str, instance)

    def get_state(self, key: StateKey[T]) -> T | None:
        """获取状态"""
        key_str = str(key)
        return self._states.get(key_str)

    def get_typed_state(self, key: StateKey[T]) -> T | None:
        """获取类型化状态"""
        return self.get_state(key)

    def has_state(self, key: StateKey) -> bool:
        """检查状态是否存在"""
        return str(key) in self._states

    def remove_state(self, key: StateKey) -> bool:
        """移除状态"""
        key_str = str(key)
        if key_str in self._states:
            del self._states[key_str]
            if key_str in self._state_metadata:
                del self._state_metadata[key_str]
            logger.debug(f"【StateManager】移除状态: {key_str}")
            return True
        return False

    def get_states_by_type(self, state_type: StateType) -> dict[str, Any]:
        """根据类型获取状态"""
        result = {}
        for key, metadata in self._state_metadata.items():
            if metadata.state_type == state_type:
                result[key] = self._states.get(key)
        return result

    def get_all_state_keys(self) -> list[str]:
        """获取所有状态键"""
        return list(self._states.keys())

    def get_state_metadata(self, key: StateKey) -> StateMetadata | None:
        """获取状态元数据"""
        return self._state_metadata.get(str(key))

    def add_state_listener(self, key: StateKey, listener: Callable[[Any], None]) -> None:
        """添加状态变化监听器"""
        key_str = str(key)
        if key_str not in self._state_listeners:
            self._state_listeners[key_str] = []
        self._state_listeners[key_str].append(listener)
        logger.debug(f"【StateManager】添加状态监听器: {key_str}")

    def remove_state_listener(self, key: StateKey, listener: Callable[[Any], None]) -> bool:
        """移除状态变化监听器"""
        key_str = str(key)
        if key_str in self._state_listeners and listener in self._state_listeners[key_str]:
            self._state_listeners[key_str].remove(listener)
            return True
        return False

    def _notify_state_change(self, key: str, instance: Any) -> None:
        """通知状态变化"""
        if key in self._state_listeners:
            for listener in self._state_listeners[key]:
                try:
                    listener(instance)
                except (TypeError, ValueError, RuntimeError) as e:
                    logger.error(f"【StateManager】状态监听器执行失败 {key}: {type(e).__name__} - {e}")

    def add_startup_hook(self, hook: Callable) -> None:
        """添加启动钩子"""
        self._startup_hooks.append(hook)

    def add_shutdown_hook(self, hook: Callable) -> None:
        """添加关闭钩子"""
        self._shutdown_hooks.append(hook)

    async def _execute_startup_hooks(self) -> None:
        """执行启动钩子"""
        for hook in self._startup_hooks:
            try:
                if asyncio.iscoroutinefunction(hook):
                    await hook()
                else:
                    hook()
            except (TypeError, ValueError, RuntimeError) as e:
                logger.error(f"【StateManager】启动钩子执行失败: {type(e).__name__} - {e}")

    async def _execute_shutdown_hooks(self) -> None:
        """执行关闭钩子"""
        for hook in self._shutdown_hooks:
            try:
                if asyncio.iscoroutinefunction(hook):
                    await hook()
                else:
                    hook()
            except (TypeError, ValueError, RuntimeError) as e:
                logger.error(f"【StateManager】关闭钩子执行失败: {type(e).__name__} - {e}")

    async def shutdown(self) -> None:
        """关闭状态管理器"""
        if self._shutting_down:
            return

        self._shutting_down = True
        logger.info("【StateManager】开始关闭状态管理器...")

        await self._execute_shutdown_hooks()
        await self.clear_all_states()

        self._initialized = False
        logger.info("【StateManager】状态管理器关闭完成")

    async def clear_all_states(self) -> None:
        """清理所有状态"""
        logger.info("【StateManager】开始清理所有状态...")
        self._states.clear()
        self._state_metadata.clear()
        self._state_listeners.clear()
        logger.info("【StateManager】状态清理完成")

    def get_statistics(self) -> dict[str, Any]:
        """获取状态统计信息"""
        stats_by_type = {}
        for metadata in self._state_metadata.values():
            state_type = metadata.state_type.value
            if state_type not in stats_by_type:
                stats_by_type[state_type] = 0
            stats_by_type[state_type] += 1

        return {
            "total_states": len(self._states),
            "states_by_type": stats_by_type,
            "listeners_count": sum(len(listeners) for listeners in self._state_listeners.values()),
            "startup_hooks": len(self._startup_hooks),
            "shutdown_hooks": len(self._shutdown_hooks),
            "initialized": self._initialized,
            "shutting_down": self._shutting_down,
        }

    @property
    def initialized(self) -> bool:
        """是否已初始化"""
        return self._initialized

    @property
    def shutting_down(self) -> bool:
        """是否正在关闭"""
        return self._shutting_down


_cached_state_manager = None


def get_state_manager() -> StateManager | None:
    """获取状态管理器实例"""
    global _cached_state_manager

    if _cached_state_manager is not None:
        return _cached_state_manager

    from framework.starter_di.core.container.container_utils import get_application_context

    app_context = get_application_context()
    try:
        _cached_state_manager = app_context.get_bean(bean_type=StateManager)
    except (DiContainerException, DiInjectionException):
        _cached_state_manager = None

    if _cached_state_manager is None:
        logger.info("【StateManager】无法从应用上下文获取状态管理器实例，可能DI尚未初始化")

    return _cached_state_manager


def register_state(key: StateKey[T], instance: T) -> None:
    """注册状态的便捷函数"""
    state_manager = get_state_manager()
    if state_manager:
        state_manager.register_state(key, instance)
    else:
        logger.info(f"【StateManager】无法注册状态，状态管理器未初始化 (键={key})")


def get_state(key: StateKey[T]) -> T | None:
    """获取状态的便捷函数"""
    state_manager = get_state_manager()
    if state_manager:
        return state_manager.get_state(key)
    else:
        logger.info(f"【StateManager】无法获取状态，状态管理器未初始化 (键={key})")
        return None
