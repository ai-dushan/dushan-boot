from typing import Any, Protocol, runtime_checkable

from framework.starter_job.enum.job_execution_status import JobExecutionStatus


@runtime_checkable
class JobHandler(Protocol):
    """任务处理器协议"""

    async def execute(self, param: str | None, context: dict[str, Any] | None = None) -> Any: ...

    async def pre_execute(self, context: dict[str, Any]) -> bool:
        """前置钩子，返回 False 跳过执行"""
        return True

    async def post_execute(self, result: Any, context: dict[str, Any]) -> None:
        """任务成功执行后的处理钩子"""
        pass

    async def on_error(self, error: Exception, context: dict[str, Any]) -> JobExecutionStatus:
        """异常钩子，返回任务最终状态"""
        return JobExecutionStatus.FAILED

    def get_timeout(self) -> int | None:
        """获取任务执行超时时间（毫秒），返回 None 表示不设置超时"""
        return None

    def get_retry_policy(self) -> dict[str, Any]:
        """重试策略，返回 {'max_retries': N, 'retry_interval': ms}"""
        return {}

    @classmethod
    def get_handler_config_schema(cls) -> dict[str, Any] | None:
        """获取处理器的配置参数 JSON Schema 定义"""
        return None
