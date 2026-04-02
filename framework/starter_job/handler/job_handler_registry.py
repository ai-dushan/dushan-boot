from threading import RLock

from loguru import logger

from framework.starter_di.decorators.components import framework
from framework.starter_job.handler.job_handler import JobHandler


@framework
class JobHandlerRegistry:
    """任务处理器注册表（单例）"""

    def __init__(self):
        self._registry: dict[str, JobHandler] = {}
        self._lock = RLock()

    def register(self, name: str, handler: JobHandler) -> None:
        """注册任务处理器"""
        with self._lock:
            if name in self._registry:
                logger.info(f"【JobHandlerRegistry】处理器 '{name}' 已存在，将被覆盖")
            self._registry[name] = handler

    def get(self, name: str) -> JobHandler | None:
        """根据名称获取处理器"""
        with self._lock:
            return self._registry.get(name)

    def get_all(self) -> dict[str, JobHandler]:
        """获取所有已注册的处理器"""
        with self._lock:
            return self._registry.copy()

    def contains(self, name: str) -> bool:
        """检查处理器是否已注册"""
        with self._lock:
            return name in self._registry
