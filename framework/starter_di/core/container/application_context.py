import inspect
import os
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

from fastapi import FastAPI


class ApplicationContext:
    """应用上下文，统一管理所有容器和组件"""

    _instance = None
    _instance_lock = threading.RLock()

    def __new__(cls):
        if cls._instance is None:
            with cls._instance_lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized") or not self._initialized:
            self._app_config = None
            self._environment = {}
            self._active_profiles = ["default"]
            self._properties = {}
            self._startup_hooks = []
            self._shutdown_hooks = []
            self._bean_definitions = {}
            self._singletons = {}
            self._post_processors = []
            self._injector_container = None
            self._state_components = {}
            self._fastapi_app = None
            self._initialized = False

    def configure(self, app_config=None, profiles: list[str] | None = None, **properties):
        """配置应用上下文"""
        if app_config:
            self._app_config = app_config
        if profiles:
            self._active_profiles = profiles
        self._properties.update(properties)
        return self

    def set_property(self, key: str, value: Any):
        """设置属性"""
        self._properties[key] = value

    def get_property(self, key: str, default_value: Any = None) -> Any:
        """获取属性"""
        if key in self._properties:
            return self._properties[key]

        if self._app_config and hasattr(self._app_config, key):
            return getattr(self._app_config, key)

        env_key = key.upper().replace(".", "_")
        env_value = os.getenv(env_key)
        if env_value is not None:
            return env_value

        return default_value

    def is_profile_active(self, profile: str) -> bool:
        """检查配置文件是否激活"""
        return profile in self._active_profiles

    def register_bean(self, name: str, bean_class=None, instance: Any = None, scope: str = "singleton", **kwargs):
        """注册 Bean 定义"""
        if instance is not None:
            self._singletons[name] = instance
        else:
            self._bean_definitions[name] = {"class": bean_class, "scope": scope, "kwargs": kwargs}

    def get_bean(self, name: str = None, bean_type=None) -> Any | None:
        """获取 Bean 实例"""
        if name and name in self._singletons:
            return self._singletons[name]

        if bean_type and self._injector_container:
            return self._injector_container.get_instance(bean_type)
        return None

    def contains_bean(self, name: str) -> bool:
        """检查是否包含 Bean"""
        return name in self._singletons or name in self._bean_definitions

    def register_state_component(self, key: str, instance: Any):
        """注册状态组件"""
        self._state_components[key] = instance

    def get_state_component(self, key: str) -> Any | None:
        """获取状态组件"""
        return self._state_components.get(key)

    def set_fastapi_app(self, app: FastAPI) -> None:
        """设置 FastAPI 应用实例"""
        self._fastapi_app = app

    def get_fastapi_app(self) -> FastAPI | None:
        """获取 FastAPI 应用实例"""
        return self._fastapi_app

    def add_startup_hook(self, hook: Callable):
        """添加启动钩子"""
        self._startup_hooks.append(hook)

    def add_shutdown_hook(self, hook: Callable):
        """添加关闭钩子"""
        self._shutdown_hooks.append(hook)

    async def initialize(self, app: FastAPI = None, project_root: Path = None, config=None):
        """初始化应用上下文"""
        if self._initialized:
            return

        from loguru import logger

        logger.info("【ApplicationContext】开始初始化应用上下文...")

        self._injector_container = None
        if project_root and config:
            from framework.starter_di.core.container.injector_container import InjectorContainer

            self._injector_container = InjectorContainer()
            self._injector_container.startup(app, project_root, config)

        for hook in self._startup_hooks:
            try:
                if inspect.iscoroutinefunction(hook):
                    await hook()
                else:
                    hook()
            except (TypeError, ValueError, RuntimeError) as e:
                logger.error(f"【ApplicationContext】启动钩子执行失败: {type(e).__name__} - {e}")

        self._initialized = True
        logger.info("【ApplicationContext】应用上下文初始化完成")

    async def shutdown(self):
        """关闭应用上下文"""
        from loguru import logger

        logger.info("【ApplicationContext】开始关闭应用上下文...")

        for hook in self._shutdown_hooks:
            try:
                if inspect.iscoroutinefunction(hook):
                    await hook()
                else:
                    hook()
            except (TypeError, ValueError, RuntimeError) as e:
                logger.error(f"【ApplicationContext】关闭钩子执行失败: {type(e).__name__} - {e}")

        if self._injector_container:
            await self._injector_container.shutdown()

        self._initialized = False
        logger.info("【ApplicationContext】应用上下文关闭完成")

    def get_injector_container(self):
        """获取注入器容器"""
        return self._injector_container

    @property
    def initialized(self) -> bool:
        return self._initialized
