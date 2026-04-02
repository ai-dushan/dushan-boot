"""
Demo 模块错误码
==============
Role: 定义 module_demo 的业务错误码（10 位编号 1_100_xxx_xxx）
Deps: ErrorCode / @error_code
Called-by: ProbeServiceImpl
"""

from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.registry.error_code_decorator import error_code


@error_code
class ErrorCodeConstants:
    """
    Demo 模块错误码

    编号规则：1_100_001_xxx（模块编号 100 · 探针分组 001）
    """

    # ========== 探针相关 ==========
    PROBE_NOT_EXISTS = ErrorCode(
        1_100_001_001, msg="探针不存在", message_key="demo.probe.not_exists"
    )
    PROBE_NAME_DUPLICATE = ErrorCode(
        1_100_001_002,
        msg="探针名称「{}」已存在",
        message_key="demo.probe.name_duplicate",
    )
    PROBE_EXECUTE_FAILED = ErrorCode(
        1_100_001_003, msg="探针执行失败：{}", message_key="demo.probe.execute_failed"
    )
