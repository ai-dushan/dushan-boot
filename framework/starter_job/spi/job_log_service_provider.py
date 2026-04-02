from datetime import datetime
from typing import Protocol, runtime_checkable


@runtime_checkable
class JobLogServiceProvider(Protocol):
    """SPI 接口：任务日志服务协议（由业务层实现）"""

    async def create_job_log(self, job_id: int, begin_time: datetime,
                             job_handler_name: str, job_handler_param: str,
                             execute_index: int) -> int:
        """创建任务执行日志，返回日志 ID"""
        ...

    async def update_job_log_result_async(self, log_id: int, end_time: datetime,
                                          duration: int, success: bool, result: str) -> None:
        """更新任务执行日志结果"""
        ...
