"""
通用状态枚举
===========
Role: 定义全局通用的启用/禁用状态
Deps: BaseEnum
Called-by: DO 的 status 字段、Service 默认值
"""

from framework.common.enums.base_enum import BaseEnum


class CommonStatusEnum(BaseEnum):
    ENABLE = (0, "开启")
    DISABLE = (1, "关闭")
