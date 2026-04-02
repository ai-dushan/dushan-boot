"""
探针 Service 实现
================
Role: 实现探针的 CRUD 业务逻辑
Deps: ProbeMapper / ErrorCodeConstants
Called-by: ProbeController
"""

from typing import override

from framework.common.exception.exceptions.service_exception import ServiceException
from framework.common.page.dto.page_result import PageResult
from framework.starter_di.decorators.components import Inject, service

from module_demo.controller.admin.probe.vo.probe_page_req_vo import ProbePageReqVO
from module_demo.controller.admin.probe.vo.probe_save_req_vo import ProbeSaveReqVO
from module_demo.dal.dataobject.probe.probe_do import ProbeDO
from module_demo.dal.mysql.probe.probe_mapper import ProbeMapper
from module_demo.enums.error_code_constants import ErrorCodeConstants
from module_demo.service.probe.probe_service import ProbeService


@service(interface=ProbeService)
class ProbeServiceImpl(ProbeService):
    """探针 Service 实现"""

    _probe_mapper: ProbeMapper = Inject()

    @override
    async def create_probe(self, create_req_vo: ProbeSaveReqVO) -> int:
        """创建探针"""
        await self._validate_probe_name_unique(name=create_req_vo.name, exclude_id=None)
        probe = ProbeDO(**create_req_vo.model_dump(exclude={"id"}))
        await self._probe_mapper.insert(probe)
        return probe.id

    @override
    async def update_probe(self, update_req_vo: ProbeSaveReqVO) -> None:
        """更新探针"""
        await self._validate_probe_exists(update_req_vo.id)
        await self._validate_probe_name_unique(
            name=update_req_vo.name, exclude_id=update_req_vo.id
        )
        probe = ProbeDO(**update_req_vo.model_dump())
        await self._probe_mapper.update_by_id(probe)

    @override
    async def delete_probe(self, probe_id: int) -> None:
        """删除探针"""
        await self._validate_probe_exists(probe_id)
        await self._probe_mapper.delete_by_id(probe_id)

    @override
    async def get_probe(self, probe_id: int) -> ProbeDO | None:
        """获取探针详情"""
        return await self._probe_mapper.select_by_id(probe_id)

    @override
    async def get_probe_page(self, page_req_vo: ProbePageReqVO) -> PageResult[ProbeDO]:
        """分页查询探针"""
        return await self._probe_mapper.select_page(page_req_vo)

    # ==================== 私有校验方法 ====================

    async def _validate_probe_exists(self, probe_id: int) -> ProbeDO:
        """校验探针是否存在"""
        probe = await self._probe_mapper.select_by_id(probe_id)
        if probe is None:
            raise ServiceException(ErrorCodeConstants.PROBE_NOT_EXISTS)
        return probe

    async def _validate_probe_name_unique(
        self, name: str, exclude_id: int | None
    ) -> None:
        """校验探针名称唯一性"""
        existing = await self._probe_mapper.select_by_name(name)
        if existing is not None and existing.id != exclude_id:
            raise ServiceException(ErrorCodeConstants.PROBE_NAME_DUPLICATE, name)
