"""
探针分页请求 VO
==============
Role: 接收前端探针分页查询参数
Deps: PageParam
Called-by: ProbeController
"""

from typing import Annotated

from pydantic import Field

from framework.common.page.dto.page_param import PageParam


class ProbePageReqVO(PageParam):
    """探针分页查询请求"""

    name: Annotated[
        str | None, Field(default=None, description="探针名称（模糊匹配）")
    ] = None

    probe_type: Annotated[
        int | None, Field(default=None, description="探针类型【ProbeTypeEnum】")
    ] = None

    status: Annotated[int | None, Field(default=None, description="状态")] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"name": "DI", "probeType": 1, "status": 0, "pageNo": 1, "pageSize": 10}
            ]
        }
    }
