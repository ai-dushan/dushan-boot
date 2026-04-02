"""任务调度配置"""

from pydantic import Field
from pydantic_settings import BaseSettings


class JobSettings(BaseSettings):
    """任务调度配置"""

    job_store_table_name: str = Field(default="infra_apscheduler_jobs", description="APScheduler 存储表名")
    job_defaults_coalesce: bool = Field(default=False, description="是否合并执行错过的任务")
    job_defaults_max_instances: int = Field(default=3, description="同一任务最大并发实例数")
    job_defaults_misfire_grace_time: int | None = Field(default=60, description="任务执行超时宽限期(秒)")
    log_result_max_length: int = Field(default=4000, description="任务结果日志最大长度")
    default_timezone: str = Field(default="Asia/Shanghai", description="调度器默认时区")

    model_config = {"env_prefix": "APSCHEDULER_"}
