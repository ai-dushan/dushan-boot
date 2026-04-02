class RetryPolicy:
    """重试策略"""

    def __init__(self, max_retries: int, retry_interval_ms: int):
        self.max_retries = max(max_retries, 0)
        self.retry_interval_ms = max(retry_interval_ms, 0)

    def total_attempts(self) -> int:
        """总尝试次数 = 1(首次) + 最大重试次数"""
        return self.max_retries + 1

    def has_more_retries(self, current_attempt: int) -> bool:
        """判断是否还能继续重试"""
        return current_attempt < self.total_attempts()

    def get_wait_seconds(self) -> float:
        """获取重试间隔（秒）"""
        return self.retry_interval_ms / 1000.0 if self.retry_interval_ms > 0 else 0.0
