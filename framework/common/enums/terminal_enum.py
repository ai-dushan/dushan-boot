"""
终端类型枚举
===========
Role: 定义终端来源类型（如 Web、App、未知）
Deps: BaseEnum
Called-by: WebFrameworkUtils / Context
"""

from framework.common.enums.base_enum import BaseEnum


class TerminalEnum(BaseEnum):
    """终端类型枚举"""

    UNKNOWN = (0, "未知")
    WECHAT_MINI_PROGRAM = (10, "微信小程序")
    WECHAT_WAP = (11, "微信公众号")
    H5 = (20, "H5 网页")
    APP = (31, "APP")
    WEB = (40, "Web 后台")

    def __init__(self, code: int, label: str):
        self._code = code
        self._label = label

    @property
    def code(self) -> int:
        return self._code

    @property
    def label(self) -> str:
        return self._label
