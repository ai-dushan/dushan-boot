"""
ASGI 入口 — 创建 FastAPI 实例。

被调用方：app.py 通过 uvicorn/granian 加载 server.starter_server:app
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from loguru import logger

from framework.common.config.env_loader import EnvLoader
from framework.common.exception.core.exception_handler import (
    register_exception_handlers,
)
from framework.starter_web.json.json_util import CustomJSONResponse
from server.bootstrap.bootstrapper import bootstrap_app, shutdown_app
from server.bootstrap.context import AppBootstrapContext
from server.config.app_settings import AppSettings
from server.middleware.core.middleware import MIDDLEWARE_CONFIG
from server.routes.welcome_route import welcome_router

def create_app() -> FastAPI:
    """创建 FastAPI 应用实例"""
    base_dir = Path(__file__).resolve().parents[1]
    app_settings = EnvLoader.get_config(AppSettings, base_dir=str(base_dir))

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        try:
            ctx = AppBootstrapContext(app=app, base_dir=base_dir, settings=app_settings)
            await bootstrap_app(ctx)
        except Exception as e:
            logger.opt(exception=True).error(f"Lifespan startup 异常: {e}")
            raise
        yield
        try:
            await shutdown_app(ctx)
        except Exception as e:
            logger.opt(exception=True).error(f"Lifespan shutdown 异常: {e}")

    sorted_middlewares = [
        mw for _, mw in sorted(MIDDLEWARE_CONFIG, key=lambda x: x[0], reverse=True)
    ]

    app = FastAPI(
        title=app_settings.name,
        debug=app_settings.debug,
        version=app_settings.version,
        lifespan=lifespan,
        middleware=sorted_middlewares,
        default_response_class=CustomJSONResponse,
    )

    register_exception_handlers(app)

    # 静态文件
    from starlette.staticfiles import StaticFiles
    static_dir = base_dir / "static"
    if static_dir.is_dir():
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    # 欢迎页
    app.include_router(welcome_router)

    return app


# ASGI 入口
app = create_app()
