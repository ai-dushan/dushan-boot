"""
欢迎页路由 — 根路径 `/` 渲染 Jinja2 模板。

职责：展示项目信息、框架核心能力、Playground 入口
依赖：Jinja2Templates / AppSettings
被调用：starter_server
"""

import sys
from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

from server.config.app_settings import AppSettings

BASE_DIR = Path(__file__).resolve().parents[2]
TEMPLATES_DIR = BASE_DIR / "templates"

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

welcome_router = APIRouter(tags=["welcome"])


def _is_module_demo_enabled() -> bool:
    """检测 module_demo 是否已加载"""
    module_demo_path = BASE_DIR / "module_demo" / "router.py"
    return module_demo_path.exists()


@welcome_router.get("/", include_in_schema=False)
async def welcome_page(request: Request):
    """渲染欢迎页"""
    from framework.common.config.env_loader import EnvLoader

    settings = EnvLoader.get_config(AppSettings, base_dir=str(BASE_DIR))

    python_version = (
        f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    )

    return templates.TemplateResponse(
        "welcome/welcome.html.j2",
        {
            "request": request,
            "app_name": settings.name,
            "version": settings.version,
            "env": settings.env,
            "host": settings.host,
            "port": settings.port,
            "python_version": python_version,
            "playground_enabled": _is_module_demo_enabled(),
        },
    )
