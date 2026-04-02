"""
探针 Service 接口
================
Role: 定义探针业务操作的 Protocol 接口
Deps: 无
Called-by: ProbeController（通过 DI 注入实现类）
"""

from typing import Protocol, runtime_checkable

from framework.common.page.dto.page_result import PageResult

from module_demo.controller.admin.probe.vo.probe_page_req_vo import ProbePageReqVO
from module_demo.controller.admin.probe.vo.probe_save_req_vo import ProbeSaveReqVO
from module_demo.dal.dataobject.probe.probe_do import ProbeDO


@runtime_checkable
class ProbeService(Protocol):
    """探针 Service 接口"""

    async def create_probe(self, create_req_vo: ProbeSaveReqVO) -> int:
        """创建探针"""
        ...

    async def update_probe(self, update_req_vo: ProbeSaveReqVO) -> None:
        """更新探针"""
        ...

    async def delete_probe(self, probe_id: int) -> None:
        """删除探针"""
        ...

    async def get_probe(self, probe_id: int) -> ProbeDO | None:
        """获取探针详情"""
        ...

    async def get_probe_page(self, page_req_vo: ProbePageReqVO) -> PageResult[ProbeDO]:
        """分页查询探针"""
        ...
