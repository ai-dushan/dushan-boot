"""
探针 Controller
==============
Role: 探针 CRUD 路由
Deps: ProbeService / Result
Called-by: admin_router
"""

from fastapi import APIRouter, Depends

from framework.common.page.core.data_paginator import DataPaginator
from framework.common.response.result import Result
from framework.starter_di.decorators.controller_dependencies import inject

from module_demo.controller.admin.probe.vo.probe_page_req_vo import ProbePageReqVO
from module_demo.controller.admin.probe.vo.probe_resp_vo import ProbeRespVO
from module_demo.controller.admin.probe.vo.probe_save_req_vo import ProbeSaveReqVO
from module_demo.convert.probe.probe_convert import ProbeConvert
from module_demo.service.probe.probe_service import ProbeService

probe_router = APIRouter(prefix="/probe", tags=["Demo - 探针管理"])


@probe_router.post("/create", summary="创建探针")
async def create_probe(
    create_req_vo: ProbeSaveReqVO,
    probe_service: ProbeService = Depends(inject(ProbeService)),
) -> Result[int]:
    """创建探针"""
    probe_id = await probe_service.create_probe(create_req_vo)
    return Result.success(probe_id)


@probe_router.put("/update", summary="更新探针")
async def update_probe(
    update_req_vo: ProbeSaveReqVO,
    probe_service: ProbeService = Depends(inject(ProbeService)),
) -> Result[bool]:
    """更新探针"""
    await probe_service.update_probe(update_req_vo)
    return Result.success(True)


@probe_router.delete("/delete", summary="删除探针")
async def delete_probe(
    probe_id: int,
    probe_service: ProbeService = Depends(inject(ProbeService)),
) -> Result[bool]:
    """删除探针"""
    await probe_service.delete_probe(probe_id)
    return Result.success(True)


@probe_router.get("/get", summary="获取探针详情")
async def get_probe(
    probe_id: int,
    probe_service: ProbeService = Depends(inject(ProbeService)),
) -> Result[ProbeRespVO]:
    """获取探针详情"""
    probe = await probe_service.get_probe(probe_id)
    return Result.success(ProbeConvert.convert(probe))


@probe_router.get("/page", summary="分页查询探针")
async def get_probe_page(
    page_req_vo: ProbePageReqVO = Depends(),
    probe_service: ProbeService = Depends(inject(ProbeService)),
) -> Result:
    """分页查询探针"""
    page_result = await probe_service.get_probe_page(page_req_vo)
    return Result.success(
        DataPaginator.get_paginated_response(page_result, model_class=ProbeRespVO)
    )
