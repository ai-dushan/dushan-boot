from enum import Enum


class JobExecutionStatus(Enum):
    """任务执行状态枚举"""
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    RETRY = "RETRY"
    SKIPPED = "SKIPPED"
