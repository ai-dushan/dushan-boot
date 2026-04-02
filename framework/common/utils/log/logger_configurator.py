"""
日志配置器
=========
Role: 初始化 loguru（控制台/文件/JSON 结构化日志 + 压测模式）
Deps: LogSettings / EnvConfigProvider / starter_di
Called-by: 应用启动入口
"""

import os
import sys
from pathlib import Path

from loguru import logger

from framework.common.config.env_loader import EnvLoader
from framework.starter_di.decorators.components import util
from server.config.log_settings import LogSettings


@util
class LoggerConfigurator:
    """日志配置器类"""

    # 常量定义
    PROJECT_ROOT = Path(__file__).resolve().parents[4]
    LOG_DIR = Path(os.getenv("LOG_ROOT_DIR", PROJECT_ROOT / "server" / "logs"))

    DEFAULT_ROTATION = "20 MB"

    # 标准日志格式
    COMMON_FORMAT = "{time:YYYY-MM-DD HH:mm:ss.SSS} | {level:<8} | {process.id}:{thread.id} | {message} - {name}:{function}:{line}"

    # 错误日志格式 (保留换行符特性)
    ERROR_FORMAT = COMMON_FORMAT + "\n"

    # 控制台彩色格式
    CONSOLE_FORMAT = (
        "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
        "<level>{level: <8}</level> | "
        "<level>{message}</level> - "
        "<cyan>{name}:{function}:{line}</cyan>"
    )

    def __init__(self):
        self._log_dir = self.LOG_DIR

    def log_other_error(self, pre_ex: Exception, message: str | None = None) -> None:
        """统一的跨层异常记录：用于记录非当前 except 获取的异常对象"""
        msg = message or "外层统一记录"
        # loguru 的 opt(exception=...) 可以很好地处理异常堆栈
        logger.opt(exception=pre_ex).error(msg)

    def _add_file_sink(
        self,
        log_path: Path,
        level: str,
        suffix: str,
        retention: str,
        config: LogSettings,
        *,
        is_error: bool = False,
    ) -> None:
        """添加文件日志 Sink"""
        if not config.get_effective_file_enabled():
            return

        level_upper = level.upper()
        if level_upper == "NONE":
            return

        def filter_func(record: dict) -> bool:
            return record["level"].name == level_upper

        filename = f"{{time:YYYY-MM-DD}}_{suffix}.log"

        logger.add(
            sink=log_path / filename,
            level=level_upper,
            filter=filter_func,
            rotation=config.rotation_size or self.DEFAULT_ROTATION,
            retention=retention,
            encoding="utf-8",
            enqueue=config.enqueue,
            compression=config.compression,
            format=self.ERROR_FORMAT if is_error else self.COMMON_FORMAT,
            catch=True,
            backtrace=True,  # 生产环境如果日志过大，可考虑 False
            diagnose=True,  # 生产环境建议 False，避免泄露敏感变量值
        )

    def configure_logging(self, app_env: str | None = None) -> None:
        """初始化日志配置"""
        # 使用静态 ENV 加载配置
        log_config = EnvLoader.get_config(LogSettings)

        env = (app_env or os.getenv("APP_ENV", "dev")).lower()

        # 1. 重置所有 handler
        logger.remove()

        # 2. 准备目录
        try:
            self._log_dir.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            # 使用 stderr 输出启动时的严重错误，避免 logger 尚未初始化导致丢失
            sys.stderr.write(
                f"Critical: Failed to create log directory {self._log_dir}: {e}\n"
            )

        # 3. 控制台输出（压测模式下自动提升到 WARNING）
        console_level = log_config.get_effective_console_level().upper()
        if console_level != "NONE":
            logger.add(
                sink=sys.stdout,
                level=console_level,
                format=self.CONSOLE_FORMAT,
                colorize=(env == "dev"),
                # 开发环境同步写入便于调试，生产环境异步避免阻塞
                enqueue=(env != "dev" and log_config.enqueue),
                catch=True,
                backtrace=False,  # 控制台关闭完整调用链回溯，避免超长堆栈挤出关键信息
                diagnose=False,  # 控制台关闭变量诊断，完整诊断保留在文件日志中
            )

        # 4. 文件输出 (Info, Warning, Error)
        # 检查配置中是否激活了对应类型
        active_types = log_config.file_active_types or []

        if "info" in active_types:
            self._add_file_sink(
                self._log_dir,
                log_config.file_level_info,
                "info",
                log_config.retention_info,
                log_config,
            )

        if "warning" in active_types:
            self._add_file_sink(
                self._log_dir,
                log_config.file_level_warning,
                "warning",
                log_config.retention_warn,
                log_config,
            )

        if "error" in active_types:
            self._add_file_sink(
                self._log_dir,
                log_config.file_level_error,
                "error",
                log_config.retention_error,
                log_config,
                is_error=True,
            )

        # 5. JSON 结构化日志 (用于 ELK 等收集)
        if log_config.enable_json_format:
            json_filename = f"{{time:YYYY-MM-DD}}_structured_{env}.jsonl"
            logger.add(
                sink=self._log_dir / json_filename,
                level="INFO",
                rotation=log_config.rotation_size,
                retention=log_config.retention_info,
                encoding="utf-8",
                serialize=True,  # 直接使用 loguru 内置序列化
                enqueue=log_config.enqueue,
                compression=log_config.compression,
            )

        # 初始化完成日志
        if log_config.loadtest_mode:
            logger.warning(
                f"⚡ 压测模式已开启: 文件日志已关闭, 控制台级别=WARNING, Dir: {self._log_dir}"
            )
        else:
            logger.debug(f"Logging initialized. Dir: {self._log_dir}, Env: {env}")
