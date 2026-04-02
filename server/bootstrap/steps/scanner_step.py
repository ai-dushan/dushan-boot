from __future__ import annotations

from loguru import logger

from framework.starter_scanner.core.scanner_engine import ScannerEngine
from framework.starter_scanner.integration.module_integration import ModuleSettingsIntegration
from server.bootstrap.context import AppBootstrapContext


async def step_scan_components(ctx: AppBootstrapContext) -> None:
    """
    执行组件扫描
    """
    config = ModuleSettingsIntegration.create_config_from_module_settings()
    engine = ScannerEngine(config)
    await engine.scan()
    logger.info("【Scanner】组件扫描完成")
