from __future__ import annotations

from loguru import logger

from framework.common.exception.registry.error_code_registry import ErrorCodeRegistry
from framework.starter_scanner.core.scanner_registry import ScannerRegistry
from server.bootstrap.context import AppBootstrapContext


async def step_register_error_codes(ctx: AppBootstrapContext) -> None:
    """
    注册错误码并检查冲突

    从 Scanner 扫描到的 @error_code 组件中提取错误码，
    注册到 ErrorCodeRegistry 并进行冲突检测。
    """
    error_code_classes = ScannerRegistry.get_components(component_type="error_code")
    if error_code_classes:
        ErrorCodeRegistry.register_all(error_code_classes)
    else:
        logger.debug("【ErrorCode】未发现 @error_code 组件，跳过错误码注册")
