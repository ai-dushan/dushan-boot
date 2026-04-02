import importlib
from importlib.util import find_spec
from typing import Any

from loguru import logger

from framework.starter_di.decorators.components import framework


@framework
class RouterManager:
    """路由管理器"""

    def __init__(self):
        self._module_config = None
        self.enabled: list[str] = []
        self.disabled: list[str] = []

    @property
    def module_config(self):
        """延迟加载模块配置"""
        if self._module_config is None:
            from server.config.module_settings import ModuleSettings

            self._module_config = ModuleSettings()
        return self._module_config

    def load_modules_routers(self, app: Any) -> tuple[list[str], list[str]]:
        """动态加载已启用模块的路由并注册到 app"""
        self.enabled = []
        self.disabled = []

        for module_name in self.module_config.modules_enabled or []:
            try:
                module_spec = find_spec(module_name)
                if not module_spec:
                    self.disabled.append(module_name)
                    continue

                module = importlib.import_module(module_name)

                if hasattr(module, "initialize"):
                    module.initialize(app)

                router_module_path = f"{module_name}.router"
                module_router_package = importlib.import_module(router_module_path)

                for router in getattr(module_router_package, "routers", []):
                    app.include_router(router)

                self.enabled.append(module_name)
            except Exception as e:
                self.disabled.append(module_name)
                logger.warning(f"【RouterManager】加载模块路由失败（已跳过）: {module_name} - {e}")

        return self.enabled, self.disabled
