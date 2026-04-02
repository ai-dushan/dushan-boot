from pydantic import Field
from pydantic_settings import BaseSettings


class LogSettings(BaseSettings):
    """
    日志配置类
    """

    # ---------------- 全局开关 ----------------
    enable_file_overall: bool = Field(
        default=True, description="是否启用文件日志总开关。如果为False，所有文件日志都不会写入。"
    )
    enable_json_format: bool = Field(default=False, description="是否启用 JSON 结构化日志 (通常用于 ELK/Splunk 收集)")

    # ---------------- 压测模式 ----------------
    loadtest_mode: bool = Field(
        default=False,
        description=(
            "压力测试模式。开启后自动: "
            "① 关闭文件日志写入（避免磁盘 IO 影响性能）"
            "② 控制台日志提升到 WARNING（减少输出开销）。"
            "通过环境变量 LOG_LOADTEST_MODE=true 开启"
        ),
    )

    # ---------------- 控制台设置 ----------------
    console_level: str = Field(default="DEBUG", description="控制台输出的最低级别 (DEBUG, INFO, WARNING, ERROR, NONE)")

    # ---------------- 文件通用设置 ----------------
    file_active_types: set[str] = Field(
        default_factory=lambda: {"warning", "error"},
        description="激活的文件日志类型集合。可选值: 'info', 'warning', 'error'",
    )
    rotation_size: str = Field(default="20 MB", description="日志轮转大小 (例如: '100 MB', '500 MB', '1 GB', '1 day')")
    enqueue: bool = Field(default=True, description="是否启用异步写入 (生产环境建议开启以避免阻塞主线程)")
    compression: str | None = Field(
        default="zip", description="日志压缩格式 (例如: 'zip', 'tar.gz')，设为 None 则不压缩"
    )

    # ---------------- INFO 日志详细设置 ----------------
    file_level_info: str = Field(default="INFO", description="Info 日志文件的最低记录级别")
    retention_info: str = Field(default="7 days", description="Info 日志保留时间")

    # ---------------- WARNING 日志详细设置 ----------------
    file_level_warning: str = Field(default="WARNING", description="Warning 日志文件的最低记录级别")
    retention_warn: str = Field(default="15 days", description="Warning 日志保留时间")

    # ---------------- ERROR 日志详细设置 ----------------
    file_level_error: str = Field(default="ERROR", description="Error 日志文件的最低记录级别")
    retention_error: str = Field(default="30 days", description="Error 日志保留时间 (建议保留更久以便排查历史问题)")

    model_config = {"env_prefix": "LOG_"}

    def get_effective_console_level(self) -> str:
        """获取生效的控制台日志级别（压测模式下自动提升到 WARNING）"""
        if self.loadtest_mode:
            return "WARNING"
        return self.console_level

    def get_effective_file_enabled(self) -> bool:
        """获取生效的文件日志开关（压测模式下自动关闭）"""
        if self.loadtest_mode:
            return False
        return self.enable_file_overall
