"""
Playground 调试结果 VO
====================
Role: 统一的框架能力调试结果响应
Deps: BaseVO
Called-by: PlaygroundController
"""

from typing import Annotated

from pydantic import Field

from framework.common.vo.base_vo import BaseVO


class PlaygroundRespVO(BaseVO):
    """Playground 调试结果"""

    starter: Annotated[str, Field(description="Starter 名称")]
    success: Annotated[bool, Field(description="测试是否成功")]
    result: Annotated[str, Field(description="测试结果详情")]
    duration_ms: Annotated[int, Field(description="执行耗时（毫秒）")]

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "starter": "DI",
                    "success": True,
                    "result": '{"registeredBeans": 42}',
                    "durationMs": 3,
                }
            ]
        }
    }
