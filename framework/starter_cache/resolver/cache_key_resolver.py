import re

from loguru import logger

from framework.common.exception.exceptions.illegal_argument_exception import IllegalArgumentException
from framework.starter_cache.enum.constants import MAX_TTL_SECONDS
from framework.starter_cache.exception.cache_error_code_constants import CacheErrorCodeConstants


class CacheKeyResolver:
    """缓存键解析器，解析 key#ttl 格式"""

    TTL_PATTERN = re.compile(r"^(?P<key>.+?)#(?P<ttl>\d+[smhd]?)$")

    TTL_UNIT_MAP = {"s": 1, "m": 60, "h": 3600, "d": 86400}

    @classmethod
    def _ttl_to_seconds(cls, ttl_str: str) -> int | None:
        """将 TTL 字符串转换为秒数"""
        try:
            unit = ttl_str[-1].lower()
            if unit in cls.TTL_UNIT_MAP:
                value = int(ttl_str[:-1])
                if value < 0:
                    raise IllegalArgumentException(
                        error_code=CacheErrorCodeConstants.CACHE_INVALID_TTL,
                    )
                result = value * cls.TTL_UNIT_MAP[unit]
                if result > MAX_TTL_SECONDS:
                    logger.warning(f"【CacheKeyResolver】TTL 值 {ttl_str} 超过最大允许值")
                    return MAX_TTL_SECONDS
                return result
            else:
                value = int(ttl_str)
                if value < 0:
                    raise IllegalArgumentException(
                        error_code=CacheErrorCodeConstants.CACHE_INVALID_TTL,
                    )
                if value > MAX_TTL_SECONDS:
                    logger.warning(f"【CacheKeyResolver】TTL 值 {value} 秒超过最大允许值")
                    return MAX_TTL_SECONDS
                return value
        except (ValueError, IndexError):
            logger.error(f"【CacheKeyResolver】无法将 '{ttl_str}' 解析为有效的 TTL 秒数")
            return None

    @classmethod
    def parse_key(cls, raw_identifier: str) -> tuple[str, int | None]:
        """解析原始标识符，提取键和 TTL"""
        if not isinstance(raw_identifier, str) or not raw_identifier:
            return str(raw_identifier) if raw_identifier is not None else "", None

        match = cls.TTL_PATTERN.match(raw_identifier)
        if match:
            key_part = match.group("key")
            ttl_expr = match.group("ttl")
            ttl_seconds = cls._ttl_to_seconds(ttl_expr)
            return key_part, ttl_seconds
        else:
            return raw_identifier, None
