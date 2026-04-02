"""
通用请求 VO 集合
===============
Role: 提供高频复用的通用请求 VO（单 ID / 批量 ID / 状态更新 / 类型查询 / 用户 ID）
Deps: BaseVO
Called-by: 各模块 Controller 中简单的 CRUD 接口
"""
from typing import Annotated

from pydantic import Field

from framework.common.vo.base_vo import BaseVO


class IdReqVO(BaseVO):
    """单个ID请求 VO"""

    id: Annotated[int, Field(..., description="ID")]


class IdsReqVO(BaseVO):
    """多个ID请求 VO"""

    ids: Annotated[str, Field(..., description="ID列表，逗号分隔")]


class UpdateStatusReqVO(BaseVO):
    """更新状态请求 VO（id + status）"""

    id: Annotated[int, Field(..., description="ID")]
    status: Annotated[int, Field(..., description="状态")]


class TypeReqVO(BaseVO):
    """按类型查询请求 VO"""

    type: Annotated[int, Field(..., description="类型")]


class UserIdReqVO(BaseVO):
    """按用户ID查询请求 VO"""

    user_id: Annotated[int, Field(..., description="用户编号")]
