from collections.abc import Callable
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from loguru import logger
from pydantic_settings import BaseSettings

from framework.starter_di.config.di_settings import DiSettings
from framework.starter_di.core.container.application_context import ApplicationContext
from framework.starter_di.core.state.core_state_keys import CoreStateKeys
from framework.starter_di.core.state.state_manager import StateManager
from framework.starter_di.exception.di_error_code_constants import DiErrorCodeConstants
from framework.starter_di.exception.di_exception import DiContainerException, DiStateException


class DiBootstrap:
    """DI 容器启动器"""

    def __init__(self):
        self._app_context = None
        self._state_manager = None
        self._fastapi_integration = None
        self._project_root = None
        self._app_config = None
        self._di_config = None
        self._initialized = False

        logger.info("【DiBootstrap】DI启动器已创建")

    def configure(
            self,
            project_root: Path = None,
            app_config: BaseSettings = None,
            di_config: DiSettings = None,
            profiles: list[str] = None,
            **properties,
    ) -> "DiBootstrap":
        """配置 DI 启动器"""
        if project_root:
            self._project_root = project_root
        elif not self._project_root:
            self._project_root = Path.cwd()

        self._app_config = app_config
        self._di_config = di_config

        if profiles:
            self._di_config.active_profiles = profiles

        for key, value in properties.items():
            self._di_config.custom_properties[key] = value

        logger.info(f"【DiBootstrap】配置完成 - 项目根路径: {self._project_root}")
        return self

    async def initialize(self, app: FastAPI | None = None) -> "DiBootstrap":
        """初始化 DI 系统"""
        if self._initialized:
            logger.info("【DiBootstrap】DI系统已经初始化，跳过重复初始化")
            return self

        logger.info("【DiBootstrap】开始初始化DI系统...")

        self._app_context = ApplicationContext()

        self._app_context.configure(
            app_config=self._app_config, profiles=self._di_config.active_profiles, **self._di_config.custom_properties
        )

        if app is not None:
            self._app_context.set_fastapi_app(app)
        await self._app_context.initialize(app=app, project_root=self._project_root, config=self._di_config)

        self._state_manager = self._app_context.get_bean(bean_type=StateManager)

        if self._state_manager is None:
            raise DiStateException(
                error_code=DiErrorCodeConstants.DI_STATE_MANAGER_NOT_INJECTED,
                msg="StateManager 未注入，请检查 starter_di 的组件扫描与 DI 初始化流程",
            )
        await self._state_manager.initialize()

        self._app_context.register_bean("stateManager", instance=self._state_manager)
        self._app_context.register_state_component("state_manager", self._state_manager)

        await self._register_core_states()

        self._initialized = True
        logger.info("【DiBootstrap】DI系统初始化完成")
        return self

    async def _register_core_states(self):
        """注册核心状态"""
        logger.info("【DiBootstrap】开始注册核心状态...")

        if self._app_config:
            self._state_manager.register_state(CoreStateKeys.APP_MANAGER, self._app_config)

        self._state_manager.register_state(CoreStateKeys.APPLICATION_CONTAINER, self._app_context)

        logger.info("【DiBootstrap】核心状态注册完成")

    def create_lifespan(self):
        """创建 FastAPI lifespan 上下文管理器"""

        @asynccontextmanager
        async def lifespan(app: FastAPI):
            logger.info("【DiBootstrap】FastAPI应用启动")

            if not self._initialized:
                await self.initialize(app=app)

            await self._on_fastapi_startup(app)

            yield

            logger.info("【DiBootstrap】FastAPI应用关闭")
            await self._on_fastapi_shutdown()

        return lifespan

    async def _on_fastapi_startup(self, app: FastAPI = None):
        """FastAPI 启动回调"""
        logger.info("【DiBootstrap】执行FastAPI启动回调...")

    async def _on_fastapi_shutdown(self):
        """FastAPI 关闭回调"""
        logger.info("【DiBootstrap】执行FastAPI关闭回调...")
        await self.shutdown()

    def get_bean(self, name: str = None, bean_type: type = None):
        """获取 Bean 实例"""
        if not self._initialized:
            raise DiContainerException(
                error_code=DiErrorCodeConstants.DI_SYSTEM_NOT_INITIALIZED,
            )
        return self._app_context.get_bean(name, bean_type)

    def get_state(self, state_key):
        """获取状态"""
        if not self._initialized or not self._state_manager:
            raise DiStateException(
                error_code=DiErrorCodeConstants.DI_STATE_MANAGER_NOT_READY,
                msg="DI get_state 系统或状态管理器尚未初始化",
            )
        return self._state_manager.get_state(state_key)

    def register_state(self, state_key, instance):
        """注册状态"""
        if not self._initialized or not self._state_manager:
            raise DiStateException(
                error_code=DiErrorCodeConstants.DI_STATE_MANAGER_NOT_READY,
                msg="DI register_state 系统或状态管理器尚未初始化",
            )
        self._state_manager.register_state(state_key, instance)

    def add_startup_hook(self, hook: Callable):
        """添加启动钩子"""
        if self._app_context:
            self._app_context.add_startup_hook(hook)
        if self._state_manager:
            self._state_manager.add_startup_hook(hook)

    def add_shutdown_hook(self, hook: Callable):
        """添加关闭钩子"""
        if self._app_context:
            self._app_context.add_shutdown_hook(hook)
        if self._state_manager:
            self._state_manager.add_shutdown_hook(hook)

    async def shutdown(self):
        """关闭 DI 系统"""
        if not self._initialized:
            return

        logger.info("【DiBootstrap】开始关闭DI系统...")

        if self._state_manager:
            await self._state_manager.shutdown()

        if self._app_context:
            await self._app_context.shutdown()

        self._initialized = False
        logger.info("【DiBootstrap】DI系统关闭完成")

    async def log_statistics(self) -> None:
        """输出 DI 系统统计摘要到日志"""
        if self._app_config:
            logger.info(f"【DI Statistics】环境: {self._app_config.env}")
        if self._di_config and self._di_config.active_profiles:
            logger.info(f"【DI Statistics】激活配置文件 : {', '.join(self._di_config.active_profiles)}")

        logger.info(f"【DI Statistics】项目根路径: {str(self._project_root) if self._project_root else 'N/A'}")
        if self._app_context and self._app_context.initialized:
            injector_container = self._app_context.get_injector_container()
            if injector_container:
                di_stats = injector_container.get_statistics()
                discovery = di_stats.get("discovery", {})
                activation = di_stats.get("activation", {})

                logger.info("【DI Statistics】容器: 已初始化")
                logger.info(
                    f"【DI Statistics】发现 : {discovery.get('components', 0)} 个组件, {discovery.get('aspects', 0)} 个切面"
                )

                activation_total = activation.get("total", 0)
                by_category = activation.get("by_category", {})
                sorted_cats = sorted(by_category.items())
                category_summary = ", ".join([f"{cat}: {count}" for cat, count in sorted_cats])
                logger.info(f"【DI Statistics】激活: {activation_total} 个组件 ({category_summary})")
        else:
            logger.info("【DI Statistics】容器: 未初始化")

        if self._state_manager and self._state_manager.initialized:
            state_stats = self._state_manager.get_statistics()
            logger.info(f"【DIState】状态管理器: 已初始化 ({state_stats.get('total_states', 0)} states)")

            states_by_type = state_stats.get("states_by_type", {})
            if states_by_type:
                sorted_types = sorted(states_by_type.items())
                type_summary = ", ".join([f"{stype}: {count}" for stype, count in sorted_types])
                logger.info(f"【DIState】分布: {type_summary}")
        else:
            logger.info("【DIState】状态管理器: 未初始化")

    @property
    def initialized(self) -> bool:
        """是否已初始化"""
        return self._initialized

    @property
    def app_context(self):
        """获取应用上下文"""
        return self._app_context

    @property
    def state_manager(self) -> StateManager | None:
        """获取状态管理器"""
        return self._state_manager

    @property
    def project_root(self) -> Path | None:
        """获取项目根路径"""
        return self._project_root


_di_bootstrap: DiBootstrap | None = None


def get_di_bootstrap():
    """获取全局 DI 启动器实例"""
    global _di_bootstrap
    if _di_bootstrap is None:
        _di_bootstrap = DiBootstrap()
    return _di_bootstrap


def shutdown_di_bootstrap():
    """关闭并清理全局 DI 启动器实例"""
    global _di_bootstrap
    _di_bootstrap = None
    logger.info("【DiBootstrap】全局DI启动器实例已清理")


def create_di_bootstrap() -> DiBootstrap:
    """创建并返回全局唯一的 DI 启动器实例"""
    return get_di_bootstrap()


async def quick_start(
        project_root: Path = None,
        app_config: BaseSettings = None,
        di_config: DiSettings = None,
        profiles: list[str] = None,
        **properties,
) -> DiBootstrap:
    """快速启动 DI 系统"""
    logger.info("【DiBootstrap】快速启动DI系统...")

    bootstrap = get_di_bootstrap()

    bootstrap.configure(
        project_root=project_root, app_config=app_config, di_config=di_config, profiles=profiles, **properties
    )

    await bootstrap.initialize()

    logger.info("【DiBootstrap】快速启动完成")
    return bootstrap


def create_fastapi_app(
        title: str = "FastAPI应用",
        version: str = "1.0.0",
        project_root: Path = None,
        app_config: BaseSettings = None,
        di_config: DiSettings = None,
        profiles: list[str] = None,
        **kwargs,
) -> FastAPI:
    """创建配置了 DI 的 FastAPI 应用"""
    logger.info("【DiBootstrap】创建FastAPI应用...")

    bootstrap = get_di_bootstrap()

    bootstrap.configure(project_root=project_root, app_config=app_config, di_config=di_config, profiles=profiles)

    lifespan = bootstrap.create_lifespan()

    app = FastAPI(title=title, version=version, lifespan=lifespan, **kwargs)

    logger.info("【DiBootstrap】FastAPI应用创建完成")
    return app


def get_bean(name: str = None, bean_type: type = None):
    """获取 Bean 实例的便捷函数"""
    return get_di_bootstrap().get_bean(name, bean_type)


def get_state(state_key):
    """获取状态的便捷函数"""
    from framework.starter_di.core.state.state_manager import get_state

    return get_state(state_key)


def register_state(state_key, instance):
    """注册状态的便捷函数"""
    from framework.starter_di.core.state.state_manager import register_state

    return register_state(state_key, instance)
