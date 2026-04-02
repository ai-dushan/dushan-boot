"""
错误码数据对象
=============
Role: 不可变错误码载体（code + msg + i18n message_key）
Deps: 无
Called-by: GlobalErrorCodeConstants / 各模块 ErrorCodeConstants
"""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ErrorCode:
    """错误码对象（支持国际化）"""

    code: int
    msg: str | None = None
    message_key: str | None = None

    def with_msg(self, msg: str) -> "ErrorCode":
        """创建一个相同 code、不同 msg 的 ErrorCode。"""
        return ErrorCode(code=self.code, msg=msg, message_key=self.message_key)

    def with_message_key(self, message_key: str) -> "ErrorCode":
        """创建一个相同 code、不同 message_key 的 ErrorCode。"""
        return ErrorCode(code=self.code, msg=self.msg, message_key=message_key)
