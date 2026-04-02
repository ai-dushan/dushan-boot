import importlib
from typing import Any

from loguru import logger

from framework.starter_scanner.config.scanner_config import ScannerConfig
from server.config.module_settings import ModuleSettings


class ModuleSettingsIntegration:
    """模块设置集成，用于将ModuleSettings与Scanner系统集成"""

    @staticmethod
    def create_config_from_module_settings() -> ScannerConfig:
        """从ModuleSettings创建扫描器配置"""
        try:
            module_settings = ModuleSettings()

            config = ScannerConfig(
                modules_enabled=module_settings.modules_enabled,
                base_packages=["framework", "server"],
                debug_mode=True,
            )

            logger.info(f"【Scanner】从ModuleSettings加载了 {len(module_settings.modules_enabled)} 个模块")
            return config

        except ImportError:
            logger.warning("【Scanner】无法导入ModuleSettings，使用默认配置")
            return ScannerConfig()

    @staticmethod
    def verify_module_exists(module_name: str) -> bool:
        """验证模块是否存在"""
        try:
            importlib.import_module(module_name)
            return True
        except ImportError:
            return False

    @staticmethod
    async def scan_modules(module_names: list[str] = None) -> dict[str, dict[str, list[Any]]]:
        """扫描指定的模块列表"""
        if module_names is None:
            module_settings = ModuleSettings()
            module_names = module_settings.modules_enabled

        config = ScannerConfig(modules_enabled=module_names)

        from framework.starter_scanner.core.scanner_engine import ScannerEngine

        engine = ScannerEngine(config)
        await engine.scan()

        from framework.starter_scanner.core.scanner_registry import ScannerRegistry

        return ScannerRegistry.get_components()
