from __future__ import annotations

from framework.starter_web.banner.banner_application_runner import BannerApplicationRunner
from framework.starter_web.router.router_manager import RouterManager
from server.bootstrap.context import AppBootstrapContext


async def step_print_startup_banner(ctx: AppBootstrapContext) -> None:
    """
    打印启动横幅（在日志配置后立即调用）
    """
    BannerApplicationRunner.print_startup_banner()


async def step_print_startup_complete(ctx: AppBootstrapContext) -> None:
    """
    打印启动完成信息（在所有组件初始化完成后调用）
    """
    router_manager = ctx.di_bootstrap.get_bean(bean_type=RouterManager)
    BannerApplicationRunner.print_startup_complete(
        version=ctx.settings.version,
        auther=ctx.settings.auther,
        host=ctx.settings.host,
        port=ctx.settings.port,
        enabled_modules=router_manager.enabled,
        disabled_modules=router_manager.disabled,
    )
