from typing import Any

from loguru import logger

from framework.common.utils.date.date_utils import DateUtils
from framework.starter_cache.advanced.decorator.cache_evict import CacheEvict
from framework.starter_cache.advanced.decorator.cacheable import Cacheable
from framework.starter_cache.advanced.local.local_cache import LocalCache
from framework.starter_cache.advanced.warmup.cache_warmer import CacheWarmer
from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject


@framework
class CacheStats:
    """缓存统计监控"""

    _local_cache: LocalCache = Inject()
    _cache_warmer: CacheWarmer = Inject()

    def __init__(self):
        self._date_utils = DateUtils()
        self._start_time = self._date_utils.now()

    def get_all_stats(self) -> dict[str, Any]:
        """获取所有缓存统计信息"""
        return {
            "uptime_seconds": (self._date_utils.now() - self._start_time).total_seconds(),
            "cacheable": Cacheable.get_stats(),
            "cache_evict": CacheEvict.get_stats(),
            "local_cache": self._local_cache.get_stats(),
            "cache_warmer": self._cache_warmer.get_stats(),
            "timestamp": self._date_utils.now().isoformat(),
        }

    def get_summary(self) -> dict[str, Any]:
        """获取统计摘要"""
        all_stats = self.get_all_stats()

        cacheable_stats = all_stats["cacheable"]
        local_stats = all_stats["local_cache"]

        total_hits = cacheable_stats["hits"] + local_stats["hits"]
        total_misses = cacheable_stats["misses"] + local_stats["misses"]
        total_requests = total_hits + total_misses

        overall_hit_rate = total_hits / total_requests if total_requests > 0 else 0

        return {
            "uptime_seconds": all_stats["uptime_seconds"],
            "total_requests": total_requests,
            "total_hits": total_hits,
            "total_misses": total_misses,
            "overall_hit_rate": overall_hit_rate,
            "remote_hit_rate": cacheable_stats["hit_rate"],
            "local_hit_rate": local_stats["hit_rate"],
            "total_invalidations": all_stats["cache_evict"]["invalidations"],
            "total_keys_deleted": all_stats["cache_evict"]["keys_deleted"],
            "local_cache_size": local_stats["current_size"],
            "local_cache_memory_usage_percent": local_stats["memory_usage_percent"],
            "timestamp": all_stats["timestamp"],
        }

    def reset_all_stats(self):
        """重置所有统计信息"""
        Cacheable.reset_stats()
        CacheEvict.reset_stats()
        self._local_cache.reset_stats()
        self._cache_warmer.reset_stats()
        self._start_time = self._date_utils.now()
        logger.info("【CacheStats】所有缓存统计已重置")

    def get_health_status(self) -> dict[str, Any]:
        """获取缓存健康状态"""
        summary = self.get_summary()

        is_healthy = True
        warnings = []

        if summary["overall_hit_rate"] < 0.5 and summary["total_requests"] > 100:
            is_healthy = False
            warnings.append("整体命中率低于 50%")

        if summary["local_cache_memory_usage_percent"] > 90:
            warnings.append("本地缓存内存使用超过 90%")

        cacheable_stats = Cacheable.get_stats()
        if cacheable_stats["errors"] > 0:
            error_rate = cacheable_stats["errors"] / max(summary["total_requests"], 1)
            if error_rate > 0.1:
                is_healthy = False
                warnings.append(f"缓存错误率过高: {error_rate:.2%}")

        return {
            "healthy": is_healthy,
            "warnings": warnings,
            "summary": summary,
            "timestamp": self._date_utils.now().isoformat(),
        }
