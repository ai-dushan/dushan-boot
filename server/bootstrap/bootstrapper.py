"""
启动编排入口 — Bootstrap Pipeline。

职责：按顺序执行启动步骤，每步允许失败跳过。
"""

from __future__ import annotations

from loguru import logger

from server.bootstrap.context import AppBootstrapContext
from server.bootstrap.steps import (
    step_configure_logging,
    step_init_di,
    step_init_i18n,
    step_print_startup_banner,
    step_print_startup_complete,
    step_register_error_codes,
    step_register_routes,
    step_scan_components,
)


async def bootstrap_app(ctx: AppBootstrapContext) -> None:
    """启动编排：按顺序执行启动步骤"""
    steps = [
        step_configure_logging,       # 1. 日志
        step_print_startup_banner,    # 2. Banner
        step_init_i18n,               # 3. 国际化
        step_scan_components,         # 4. 组件扫描
        step_register_error_codes,    # 5. 错误码注册
        step_init_di,                 # 6. DI 容器
        step_register_routes,         # 7. 路由注册
        step_print_startup_complete,  # 8. 启动完成
    ]

    for step in steps:
        try:
            await step(ctx)
        except Exception as e:
            logger.opt(exception=True).warning(
                f"【bootstrap】{step.__name__} 失败（已忽略）: [{type(e).__name__}] {e}"
            )


async def shutdown_app(ctx: AppBootstrapContext) -> None:
    """关闭编排：按依赖逆序关闭"""
    if ctx.database_starter:
        await ctx.database_starter.shutdown()

    if ctx.di_bootstrap:
        await ctx.di_bootstrap.shutdown()

    logger.info("【shutdown】应用已关闭")
