from __future__ import annotations

from loguru import logger

from framework.common.utils.log.logger_configurator import LoggerConfigurator
from server.bootstrap.context import AppBootstrapContext


async def step_configure_logging(ctx: AppBootstrapContext) -> None:
    """
    配置日志系统
    """
    configurator = LoggerConfigurator()
    configurator.configure_logging(app_env=ctx.settings.env)
    logger.info("【step_configure_logging】日志系统初始化完成")
