"""
探针保存请求 VO
==============
Role: 接收创建/更新探针的请求参数
Deps: BaseVO
Called-by: ProbeController
"""

from typing import Annotated

from pydantic import Field

from framework.common.vo.base_vo import BaseVO


class ProbeSaveReqVO(BaseVO):
    """探针创建/更新请求"""

    id: Annotated[
        int | None, Field(default=None, description="探针 ID（更新时必填）")
    ] = None

    name: Annotated[str, Field(description="探针名称", min_length=1, max_length=128)]

    probe_type: Annotated[int, Field(description="探针类型【ProbeTypeEnum】")]

    status: Annotated[int, Field(default=0, description="状态【CommonStatusEnum】")] = 0

    sort: Annotated[int, Field(default=0, description="排序值", ge=0)] = 0

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": 1024,
                    "name": "DI 容器测试",
                    "probeType": 1,
                    "status": 0,
                    "sort": 0,
                }
            ]
        }
    }
