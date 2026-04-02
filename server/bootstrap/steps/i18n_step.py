from __future__ import annotations

from loguru import logger

from framework.common.i18n.starter.i18n_starter import I18nStarter
from server.bootstrap.context import AppBootstrapContext
from server.config.module_settings import ModuleSettings


async def step_init_i18n(ctx: AppBootstrapContext) -> None:
    """
    初始化国际化（根据启用的模块自动加载对应的 i18n scope）
    """
    # 读取已启用的模块列表
    try:
        module_settings = ModuleSettings()
        modules_enabled = module_settings.modules_enabled
    except Exception:
        modules_enabled = []

    I18nStarter().initialize(ctx.app, ctx.settings, modules_enabled=modules_enabled)
    logger.info("【I18n】i18n 初始化完成")
