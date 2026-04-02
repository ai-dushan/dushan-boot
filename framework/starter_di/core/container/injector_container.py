"""
依赖注入容器 — 管理组件的注册与获取。

职责：从 ScannerRegistry 加载组件 → 构建 Injector → 提供实例获取
"""

import threading
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from injector import Module, singleton
from loguru import logger

from framework.starter_di.core.container.generic_component_module import GenericComponentModule
from framework.starter_di.core.manager.lifecycle_manager import LifecycleManager
from framework.starter_di.core.state.state_manager import StateManager
from framework.starter_di.decorators.component_registry import ComponentRegistry
from framework.starter_di.exception.di_error_code_constants import DiErrorCodeConstants
from framework.starter_di.exception.di_exception import DiContainerException, DiRegistrationException
from framework.starter_di.util.circular_detector import CircularDependencyDetector
from framework.starter_scanner.core.scanner_registry import ScannerRegistry


class InjectorContainer:
    """依赖注入容器"""

    _instance = None
    _instance_lock = threading.RLock()

    def __new__(cls):
        if cls._instance is None:
            with cls._instance_lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._injector = None
                    cls._instance._circular_detector = CircularDependencyDetector()
                    cls._instance._component_registry = ComponentRegistry()
                    cls._instance._lifecycle_manager = None
        return cls._instance

    def startup(self, app: FastAPI, project_root: Path, config):
        """启动依赖注入容器"""
        logger.info("【InjectorContainer】开始初始化依赖注入容器...")

        self._component_registry.clear()
        self._circular_detector = CircularDependencyDetector()

        # 配置生命周期管理器
        allow_async = bool(getattr(config, "allow_async_post_construct", False))
        self._lifecycle_manager = LifecycleManager(allow_async_post_construct=allow_async)
        enabled = bool(getattr(config, "enable_lifecycle_management", False))
        if enabled:
            self._lifecycle_manager.enable()
        else:
            self._lifecycle_manager.disable()

        # 从扫描注册表加载组件
        self._register_components_from_scanner()

        # 构建 modules
        modules = self._build_modules(config)

        # 创建注入器
        from injector import Injector
        self._injector = Injector(modules)

        logger.info("【InjectorContainer】依赖注入容器初始化完成")

    def _register_components_from_scanner(self):
        """从 ScannerRegistry 加载组件"""
        all_component_classes = ScannerRegistry.get_components()
        if not all_component_classes:
            logger.info("【InjectorContainer】ScannerRegistry 中未发现组件")
            return

        count = 0
        for cls in all_component_classes:
            if hasattr(cls, "__component_metadata__"):
                info = cls.__component_metadata__
                details = info.get("details", {})
                interface = details.get("interface", cls)
                scope = details.get("scope", singleton)
                self._component_registry.register(info.get("component_type", "unknown"), interface, cls, scope)
                count += 1

        logger.info(f"【InjectorContainer】加载 {count} 个组件")

    def _build_modules(self, config):
        """构建注入 modules"""
        modules = []
        all_components = self._component_registry.get_all()

        count = 0
        components_batch = []
        for _category, interface, impl, scope in all_components:
            components_batch.append((interface, impl, scope))
            count += 1

        if components_batch:
            modules.append(GenericComponentModule(components_batch))

        # 检测循环依赖
        if bool(getattr(config, "detect_circular_dependencies", False)):
            self._detect_circular_dependencies()

        # 核心绑定
        class CoreModule(Module):
            def configure(self, binder):
                binder.bind(StateManager, to=StateManager, scope=singleton)

        modules.append(CoreModule())

        logger.info(f"【InjectorContainer】激活 {count} 个组件")
        return modules

    def _detect_circular_dependencies(self):
        """检测循环依赖"""
        dependency_graph = ScannerRegistry.get_dependency_graph()
        self._circular_detector.dependency_graph = dependency_graph
        cycles = self._circular_detector.detect_cycles()
        if cycles:
            cycle_str = " -> ".join(c.__name__ for c in cycles[0])
            raise DiRegistrationException(
                error_code=DiErrorCodeConstants.DI_CIRCULAR_DEPENDENCY,
                msg=f"Circular dependency detected: {cycle_str}",
            )

    def get_instance(self, interface: type) -> Any:
        """从容器中获取实例"""
        if self._injector is None:
            raise DiContainerException(
                error_code=DiErrorCodeConstants.DI_INJECTOR_NOT_INITIALIZED,
                msg="注入器尚未初始化。请确保 startup() 方法已被调用。",
            )
        return self._injector.get(interface)

    async def shutdown(self):
        """关闭容器"""
        logger.info("【InjectorContainer】容器关闭")
        if self._lifecycle_manager and self._lifecycle_manager.is_enabled:
            await self._lifecycle_manager.shutdown_all()
