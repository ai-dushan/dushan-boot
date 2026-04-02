"""
Playground Controller
====================
Role: 框架能力调试接口 + Playground SSR 页面
Deps: PlaygroundService / Result / ProbeTypeEnum
Called-by: admin_router
"""

from pathlib import Path

from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates

from framework.common.response.result import Result
from framework.starter_di.decorators.controller_dependencies import inject

from module_demo.controller.admin.playground.vo.playground_resp_vo import (
    PlaygroundRespVO,
)
from module_demo.enums.probe.probe_type_enum import ProbeTypeEnum
from module_demo.service.playground.playground_service import PlaygroundService

TEMPLATES_DIR = Path(__file__).resolve().parents[4] / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

playground_router = APIRouter(prefix="/playground", tags=["Demo - Playground 调试"])


@playground_router.get("", summary="Playground 调试页面", include_in_schema=False)
async def playground_page(request: Request):
    """渲染 Playground 页面"""
    return templates.TemplateResponse(
        "module_demo/playground.html.j2",
        {"request": request, "starters": ProbeTypeEnum.get_starter_list()},
    )


@playground_router.get("/test/{starter_type}", summary="测试指定 Starter")
async def test_starter(
    starter_type: str,
    playground_service: PlaygroundService = Depends(inject(PlaygroundService)),
) -> Result[PlaygroundRespVO]:
    """调用指定 starter 的调试方法"""
    probe_type = ProbeTypeEnum.get_by_key(starter_type)
    method = getattr(playground_service, probe_type.method_name)
    resp = await method()
    return Result.success(resp)


@playground_router.get("/test-all", summary="测试所有 Starter")
async def test_all_starters(
    playground_service: PlaygroundService = Depends(inject(PlaygroundService)),
) -> Result[list[PlaygroundRespVO]]:
    """批量测试所有 starter"""
    results = []
    for member in ProbeTypeEnum:
        method = getattr(playground_service, member.method_name)
        resp = await method()
        results.append(resp)
    return Result.success(results)
