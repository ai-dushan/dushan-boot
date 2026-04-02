"""
探针 Mapper
==========
Role: 封装 demo_probe 表的 SQL 查询
Deps: BaseMapper / ProbeDO
Called-by: ProbeServiceImpl
"""

from sqlalchemy import select

from framework.common.page.dto.page_result import PageResult
from framework.starter_database.core.repository.base_mapper import BaseMapper
from framework.starter_di.decorators.components import mapper

from module_demo.controller.admin.probe.vo.probe_page_req_vo import ProbePageReqVO
from module_demo.dal.dataobject.probe.probe_do import ProbeDO


@mapper(model=ProbeDO)
class ProbeMapper(BaseMapper[ProbeDO]):
    """探针 Mapper"""

    def __init__(self):
        super().__init__(ProbeDO)

    async def select_page(self, req_vo: ProbePageReqVO) -> PageResult[ProbeDO]:
        """分页查询探针列表"""
        stmt = select(ProbeDO)
        if req_vo.name:
            stmt = stmt.where(ProbeDO.name.contains(req_vo.name))
        if req_vo.probe_type is not None:
            stmt = stmt.where(ProbeDO.probe_type == req_vo.probe_type)
        if req_vo.status is not None:
            stmt = stmt.where(ProbeDO.status == req_vo.status)
        stmt = stmt.order_by(ProbeDO.sort.asc(), ProbeDO.id.desc())
        return await self.paginate_query(stmt, req_vo.page_no, req_vo.page_size)

    async def select_by_name(self, name: str) -> ProbeDO | None:
        """根据名称精确查询"""
        stmt = select(ProbeDO).where(ProbeDO.name == name)
        result = await self.read(stmt)
        return result.scalar_one_or_none()

    async def select_list_by_type(self, probe_type: int) -> list[ProbeDO]:
        """根据类型查询列表"""
        stmt = select(ProbeDO).where(ProbeDO.probe_type == probe_type)
        result = await self.read(stmt)
        return list(result.scalars().all())
