"""
分页参数 DTO
============
Role: 基础分页参数（page_no / page_size），支持 page_size=0 不分页
Deps: BaseVO / PAGE_SIZE_MAX
Called-by: Controller 接收前端分页请求
"""

from pydantic import Field

from framework.common.page.constants.page_size_constants import (
    PAGE_SIZE_MAX,
    PAGE_SIZE_NONE,
)
from framework.common.vo.base_vo import BaseVO


class PageParam(BaseVO):
    """基础分页参数（page_no/page_size）"""

    page_no: int = Field(default=1, ge=1, description="页码，从 1 开始")
    page_size: int = Field(
        default=10, ge=0, le=PAGE_SIZE_MAX, description="每页条数，0 表示不分页"
    )

    @property
    def fetch_all(self) -> bool:
        """page_size=0 表示不分页，返回全部数据"""
        return self.page_size == PAGE_SIZE_NONE
