"""
标签管理器 — 基于 Redis Set 实现缓存标签分组和批量失效。

职责：为缓存键打标签 / 按标签批量失效 / 查询标签关联键
依赖：CacheHandler / RedisSetOperations / CacheManager
被调用：CacheWarmer / Service 层
"""

from loguru import logger

from framework.starter_cache.exception.cache_exception import CacheOperationError
from framework.starter_cache.handler.cache_handler import CacheHandler
from framework.starter_cache.handler.redis_set_operations import RedisSetOperations
from framework.starter_cache.manager.cache_manager import CacheManager
from framework.starter_di.decorators.components import framework
from framework.starter_di.decorators.inject_descriptor import Inject


@framework
class TagManager:
    """标签管理器 — 基于 Redis Set + Pipeline 实现"""

    _cache_handler: CacheHandler = Inject()
    _set_ops: RedisSetOperations = Inject()
    _cache_manager: CacheManager = Inject()

    TAG_KEY_PREFIX = "cache_tag"
    BATCH_DELETE_CHUNK_SIZE = 100

    async def add_tags_to_key(
            self,
            prefix: str,
            cache_key: str,
            tags: list[str],
            ttl: int | None = None,
    ) -> bool:
        """为缓存键添加标签"""
        if not tags:
            return True

        try:
            full_cache_key = self._cache_handler.get_cache_key(
                prefix=prefix,
                identifier_key_part=cache_key,
            )

            for tag in tags:
                tag_set_key = self._build_tag_set_key(tag)
                await self._set_ops.sadd(tag_set_key, full_cache_key, cache_name="default")

                if ttl is not None and ttl > 0:
                    client = await self._cache_manager.get_async_client("default")
                    if client:
                        await client.expire(tag_set_key, ttl + 60)

            return True
        except CacheOperationError as e:
            logger.error(f"【TagManager】添加标签到缓存键失败: {e}")
            return False

    async def invalidate_by_tag(self, tag: str) -> int:
        """根据标签失效缓存"""
        try:
            tag_set_key = self._build_tag_set_key(tag)
            cache_keys = await self._set_ops.smembers(tag_set_key, cache_name="default")
            if not cache_keys:
                return 0

            deleted_count = await self._batch_delete_cache_keys(cache_keys)
            await self._set_ops.delete_raw_key(tag_set_key, cache_name="default")

            logger.debug(f"【TagManager】根据标签 '{tag}' 失效缓存: {deleted_count} 个键")
            return deleted_count
        except CacheOperationError as e:
            logger.error(f"【TagManager】根据标签失效缓存失败: {e}")
            return 0

    async def invalidate_by_tags(self, tags: list[str]) -> int:
        """根据多个标签失效缓存"""
        total_deleted = 0
        for tag in tags:
            total_deleted += await self.invalidate_by_tag(tag)
        return total_deleted

    async def remove_key_from_tag(self, tag: str, cache_key: str) -> bool:
        """从标签中移除指定的缓存键"""
        try:
            tag_set_key = self._build_tag_set_key(tag)
            removed_count = await self._set_ops.srem(tag_set_key, cache_key, cache_name="default")
            return removed_count > 0
        except CacheOperationError as e:
            logger.error(f"【TagManager】从标签移除缓存键失败: {e}")
            return False

    async def get_tag_keys_count(self, tag: str) -> int:
        """获取标签关联的缓存键数量"""
        try:
            tag_set_key = self._build_tag_set_key(tag)
            return await self._set_ops.scard(tag_set_key, cache_name="default")
        except Exception as e:
            logger.error(f"【TagManager】获取标签键数量失败: {e}")
            return 0

    async def is_key_in_tag(self, tag: str, cache_key: str) -> bool:
        """检查缓存键是否在标签中"""
        try:
            tag_set_key = self._build_tag_set_key(tag)
            return await self._set_ops.sismember(tag_set_key, cache_key, cache_name="default")
        except Exception as e:
            logger.error(f"【TagManager】检查键是否在标签中失败: {e}")
            return False

    async def get_all_tag_keys(self, tag: str) -> set[str]:
        """获取标签的所有缓存键"""
        try:
            tag_set_key = self._build_tag_set_key(tag)
            return await self._set_ops.smembers(tag_set_key, cache_name="default")
        except Exception as e:
            logger.error(f"【TagManager】获取标签的所有键失败: {e}")
            return set()

    @staticmethod
    def _build_tag_set_key(tag: str) -> str:
        """构建标签集合键名"""
        return f"cache_tag:{tag}:keys"

    async def _batch_delete_cache_keys(self, cache_keys: set[str]) -> int:
        """使用 Pipeline 批量删除缓存键"""
        if not cache_keys:
            return 0

        try:
            client = await self._cache_manager.get_async_client("default")
            if not client:
                return 0

            cache_keys_list = list(cache_keys)
            deleted_count = 0

            for i in range(0, len(cache_keys_list), self.BATCH_DELETE_CHUNK_SIZE):
                chunk = cache_keys_list[i: i + self.BATCH_DELETE_CHUNK_SIZE]
                async with client.pipeline(transaction=False) as pipe:
                    pipe.delete(*chunk)
                    results = await pipe.execute()
                    deleted_count += results[0] if results else 0

            return deleted_count
        except Exception as e:
            logger.error(f"【TagManager】Pipeline 批量删除缓存键失败: {e}")
            return 0
