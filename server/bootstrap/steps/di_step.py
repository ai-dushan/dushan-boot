from __future__ import annotations

from loguru import logger

from framework.starter_di.starter.di_bootstrap import get_di_bootstrap
from framework.starter_di.starter.di_starter import DiStarter
from server.bootstrap.context import AppBootstrapContext


async def step_init_di(ctx: AppBootstrapContext) -> None:
    """
    初始化 DI 容器
    """
    di_bootstrap = get_di_bootstrap()
    di_starter = DiStarter(di_bootstrap)
    await di_starter.initialize(project_root=ctx.base_dir)
    ctx.di_bootstrap = di_bootstrap
    logger.info("【step_init_di】DI 初始化完成")
