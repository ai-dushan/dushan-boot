from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.registry.error_code_decorator import error_code


@error_code
class JobErrorCodeConstants:
    """
    任务调度模块错误码常量

    错误码段: 1_004_000 - 1_004_999
    """

    # 通用
    JOB_ERROR = ErrorCode(1_004_000, msg="任务调度异常", message_key="job.error")

    # 任务管理
    JOB_HANDLER_NOT_FOUND = ErrorCode(1_004_001, msg="任务处理器未找到", message_key="job.handler_not_found")
    JOB_NOT_FOUND = ErrorCode(1_004_002, msg="任务未找到", message_key="job.not_found")
    JOB_EXECUTION_FAILED = ErrorCode(1_004_003, msg="任务执行失败", message_key="job.execution_failed")

    # 调度器
    INVALID_CRON_EXPRESSION = ErrorCode(1_004_011, msg="无效的 Cron 表达式", message_key="job.invalid_cron")
    SCHEDULER_NOT_INITIALIZED = ErrorCode(
        1_004_012, msg="调度器尚未初始化", message_key="job.scheduler_not_initialized"
    )
