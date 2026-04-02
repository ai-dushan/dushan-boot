import traceback
from datetime import datetime
from typing import Any

from loguru import logger

from framework.starter_di.starter.di_bootstrap import get_bean
from framework.starter_job.config.job_config_builder import JobConfigBuilder
from framework.starter_job.spi.job_log_service_provider import JobLogServiceProvider


def _safe_serialize_result(success: bool, result_data: Any | None, exception: Exception | None) -> str:
    """将结果或异常安全序列化为字符串"""
    try:
        if not success and exception:
            return "".join(traceback.format_exception(type(exception), exception, exception.__traceback__))
        if success and result_data is not None:
            return str(result_data)
        if success:
            return "[执行成功但无返回数据]"
    except Exception as e:
        return f"[结果序列化错误: {e}]"
    return ""


def _trim_result(result_str: str) -> str:
    """根据配置裁剪结果字符串长度"""
    max_len = JobConfigBuilder.get_settings().log_result_max_length
    if isinstance(max_len, int) and max_len > 0 and len(result_str) > max_len:
        return result_str[:max_len] + "... [TRUNCATED]"
    return result_str


async def update_log_result(
        log_id: int,
        end_time: datetime,
        duration: int,
        success: bool,
        result_data: Any | None,
        exception: Exception | None,
        job_log_service: JobLogServiceProvider | None = None,
) -> None:
    """统一的任务日志结果更新工具函数"""
    result_str = _trim_result(_safe_serialize_result(success, result_data, exception))

    try:
        if job_log_service is None:
            svc = get_bean(bean_type=JobLogServiceProvider)
            if svc:
                await svc.update_job_log_result_async(
                    log_id=log_id,
                    end_time=end_time,
                    duration=duration,
                    success=success,
                    result=result_str,
                )
        else:
            await job_log_service.update_job_log_result_async(
                log_id=log_id,
                end_time=end_time,
                duration=duration,
                success=success,
                result=result_str,
            )
    except Exception as e:
        logger.error(f"【LogUtil】更新任务日志结果失败: 日志ID={log_id}, {type(e).__name__} - {e}")
