from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class JobServiceProvider(Protocol):
    """SPI 接口：任务服务协议（由业务层实现）"""

    async def get_job(self, job_id: int) -> Any:
        """根据 ID 获取任务对象，需包含 id/handler_name/handler_param/retry_count/retry_interval/status"""
        ...

    async def update_job_status(self, job_id: int, status: int) -> None:
        """更新任务状态"""
        ...

    async def sync_job(self) -> None:
        """同步任务状态"""
        ...
