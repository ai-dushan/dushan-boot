from datetime import datetime

from croniter import croniter
from loguru import logger

from framework.common.utils.date.date_utils import DateUtils
from framework.starter_di.decorators.components import util
from framework.starter_job.exception.job_error_code_constants import JobErrorCodeConstants
from framework.starter_job.exception.job_exception import JobException


@util
class CronUtil:
    """Cron 表达式工具类"""

    def __init__(self):
        self._date_utils = DateUtils()

    def _normalize(self, cron_expression: str) -> str:
        """将 cron 表达式统一转换为标准 5 段格式（内部使用）"""
        parts = cron_expression.strip().split()
        num_parts = len(parts)

        if num_parts == 5:
            if "?" in parts:
                return " ".join(p.replace("?", "*") for p in parts)
            return cron_expression.strip()

        if num_parts in (6, 7):
            standard_parts = parts[1:6]
            if standard_parts[2] == "?":
                standard_parts[2] = "*"
            if standard_parts[4] == "?":
                standard_parts[4] = "*"
            return " ".join(standard_parts)

        return cron_expression.strip()

    def is_valid(self, cron_expression: str) -> bool:
        """校验 Cron 表达式是否有效（自动兼容 Quartz 格式）"""
        try:
            croniter(self._normalize(cron_expression))
            return True
        except (ValueError, KeyError, TypeError):
            return False

    def get_next_times(self, cron_expression: str, count: int) -> list[datetime]:
        """获取接下来 N 次执行时间（自动兼容 Quartz 格式）"""
        standard_expr = self._normalize(cron_expression)
        try:
            croniter(standard_expr)
        except (ValueError, KeyError, TypeError):
            raise JobException(
                error_code=JobErrorCodeConstants.INVALID_CRON_EXPRESSION, msg=f"无效的 Cron 表达式: '{cron_expression}'"
            )

        try:
            cron = croniter(standard_expr, self._date_utils.now())
            return [cron.get_next(datetime) for _ in range(count)]
        except (ValueError, KeyError, TypeError) as e:
            raise JobException(
                error_code=JobErrorCodeConstants.INVALID_CRON_EXPRESSION,
                msg=f"无效的 Cron 表达式: '{cron_expression}': {e}",
            )

    def convert_quartz_to_standard(self, quartz_expr: str) -> str:
        """将 Quartz 格式的 Cron 表达式转换为标准格式（供外部调用）"""
        converted = self._normalize(quartz_expr)
        if self.is_valid(converted):
            return converted
        logger.info(f"【CronUtil】无法识别的 Cron 格式 '{quartz_expr}'，返回原始值")
        return quartz_expr
