"""
探针响应 VO
==========
Role: 探针列表/详情接口的响应数据结构
Deps: BaseVO
Called-by: ProbeController / ProbeConvert
"""

from datetime import datetime
from typing import Annotated

from pydantic import Field

from framework.common.vo.base_vo import BaseVO


class ProbeRespVO(BaseVO):
    """探针响应"""

    id: Annotated[int, Field(description="探针 ID")]
    name: Annotated[str, Field(description="探针名称")]
    probe_type: Annotated[int, Field(description="探针类型【ProbeTypeEnum】")]
    status: Annotated[int, Field(description="状态【CommonStatusEnum】")]
    result: Annotated[str | None, Field(description="测试结果（JSON）")]
    duration_ms: Annotated[int, Field(description="执行耗时（毫秒）")]
    sort: Annotated[int, Field(description="排序值")]
    create_time: Annotated[datetime | None, Field(description="创建时间")]

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": 1024,
                    "name": "DI 容器测试",
                    "probeType": 1,
                    "status": 0,
                    "result": '{"beans": 42}',
                    "durationMs": 12,
                    "sort": 0,
                    "createTime": "2020-05-20 05:20:00",
                }
            ]
        }
    }
