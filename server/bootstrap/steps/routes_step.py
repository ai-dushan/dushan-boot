from __future__ import annotations

from fastapi import APIRouter
from loguru import logger

from framework.starter_web.router.router_manager import RouterManager
from framework.starter_websocket.starter.websocket_starter import WebSocketStarter
from server.bootstrap.context import AppBootstrapContext


async def step_register_routes(ctx: AppBootstrapContext) -> None:
    """
    注册路由
    """
    api_router = APIRouter()

    ctx.di_bootstrap.get_bean(bean_type=RouterManager).load_modules_routers(api_router)
    ctx.app.include_router(api_router)

    # 从 DI 获取 websocket starter
    if ctx.di_bootstrap:
        ctx.websocket_starter = ctx.di_bootstrap.get_bean(bean_type=WebSocketStarter)

    logger.info("【step_register_routes】路由加载完成")
