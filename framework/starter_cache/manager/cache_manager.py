"""
缓存连接管理器 — Redis standalone 连接池管理。

职责：初始化异步/同步 Redis 连接池，提供客户端获取、Pipeline、关闭
依赖：redis / CacheNameEnum / CacheErrorCodeConstants
被调用：CacheHandler / CacheClientProvider / CacheStarter
"""

import asyncio
from typing import Any

from loguru import logger
from redis import AuthenticationError, Redis, RedisError
from redis.asyncio import ConnectionPool, Redis as AsyncRedis

from framework.starter_cache.enum.cache_name_enum import CacheNameEnum
from framework.starter_cache.enum.constants import DEFAULT_CHUNK_SIZE
from framework.starter_cache.exception.cache_error_code_constants import CacheErrorCodeConstants
from framework.starter_cache.exception.cache_exception import CacheConnectionError
from framework.starter_di.decorators.components import framework


@framework
class CacheManager:
    """缓存连接管理器（standalone 模式）"""

    def __init__(self):
        self._async_pools: dict[str, ConnectionPool] = {}
        self._async_clients: dict[str, AsyncRedis] = {}
        self._sync_clients: dict[str, Redis] = {}
        self._initialized = False
        self._cache_configs: dict[str, dict[str, Any]] = {}
        self._init_lock = asyncio.Lock()

    @property
    def is_initialized(self) -> bool:
        return self._initialized

    async def initialize(self, cache_configs: dict[str, dict[str, Any]]) -> None:
        """初始化缓存管理器"""
        async with self._init_lock:
            if self._initialized:
                logger.info("【CacheManager】缓存管理器已初始化")
                return

            self._cache_configs = cache_configs

            try:
                await self._initialize_async_pools()
                await self._initialize_sync_clients()
                self._initialized = True
                logger.info("【CacheManager】缓存管理器初始化完成")
            except Exception:
                logger.error("【CacheManager】初始化失败")
                raise CacheConnectionError(error_code=CacheErrorCodeConstants.CACHE_INIT_FAILED)

    async def _initialize_async_pools(self) -> None:
        """初始化异步连接池"""
        count = 0
        for cache_name, config in self._cache_configs.items():
            try:
                url = config["url"]
                pool_options = config["options"].copy()
                pool_options.setdefault("decode_responses", True)

                pool = ConnectionPool.from_url(url, **pool_options)
                temp_client = AsyncRedis(connection_pool=pool)
                await temp_client.ping()
                await temp_client.aclose()

                self._async_pools[cache_name] = pool
                count += 1
                logger.info(f"【CacheManager】异步连接 '{cache_name}' 初始化成功")
            except AuthenticationError:
                logger.error(f"【CacheManager】缓存 [{cache_name}] 用户名或密码错误")
            except TimeoutError:
                logger.error(f"【CacheManager】缓存 [{cache_name}] 连接超时")
            except RedisError as e:
                logger.error(f"【CacheManager】缓存 [{cache_name}] Redis 错误: {e}")

        logger.info(f"【CacheManager】异步连接池初始化完成，共 {count} 个")

    async def _initialize_sync_clients(self) -> None:
        """初始化同步客户端"""
        count = 0
        for cache_name, config in self._cache_configs.items():
            try:
                url = config["url"]
                pool_options = config["options"].copy()
                pool_options.setdefault("decode_responses", True)

                def _create(u=url, opts=pool_options):
                    client = Redis.from_url(u, **opts)
                    client.ping()
                    return client

                loop = asyncio.get_running_loop()
                client = await loop.run_in_executor(None, _create)
                self._sync_clients[cache_name] = client
                count += 1
                logger.info(f"【CacheManager】同步客户端 '{cache_name}' 初始化成功")
            except AuthenticationError:
                logger.error(f"【CacheManager】缓存 [{cache_name}] 用户名或密码错误")
            except TimeoutError:
                logger.error(f"【CacheManager】缓存 [{cache_name}] 连接超时")
            except RedisError as e:
                logger.error(f"【CacheManager】缓存 [{cache_name}] Redis 错误: {e}")

        logger.info(f"【CacheManager】同步客户端初始化完成，共 {count} 个")

    # ── 获取客户端 ──────────────────────────────────────────

    async def get_async_client(self, cache_name: str = CacheNameEnum.DEFAULT.code) -> AsyncRedis | None:
        """获取异步缓存客户端"""
        if not self._initialized:
            async with self._init_lock:
                if not self._initialized:
                    raise CacheConnectionError(error_code=CacheErrorCodeConstants.CACHE_NOT_INITIALIZED)

        if cache_name in self._async_clients:
            return self._async_clients[cache_name]

        pool = self._async_pools.get(cache_name)
        if not pool:
            logger.warning(f"【CacheManager】未找到连接池: '{cache_name}'")
            return None

        client = AsyncRedis(connection_pool=pool)
        self._async_clients[cache_name] = client
        return client

    def get_sync_client(self, cache_name: str = CacheNameEnum.DEFAULT.code) -> Redis | None:
        """获取同步缓存客户端"""
        if not self._initialized:
            raise CacheConnectionError(error_code=CacheErrorCodeConstants.CACHE_NOT_INITIALIZED)

        if cache_name in self._sync_clients:
            return self._sync_clients[cache_name]

        # 尝试按需创建
        config = self._cache_configs.get(cache_name)
        if not config:
            return None
        url = config["url"]
        pool_options = config["options"].copy()
        pool_options.setdefault("decode_responses", True)

        try:
            client = Redis.from_url(url, **pool_options)
            client.ping()
            self._sync_clients[cache_name] = client
            return client
        except Exception:
            logger.error(f"【CacheManager】创建同步客户端 '{cache_name}' 失败")
            return None

    async def pipeline(self, cache_name: str = CacheNameEnum.DEFAULT.code):
        """获取 Redis Pipeline 实例"""
        client = await self.get_async_client(cache_name)
        if not client:
            raise CacheConnectionError(
                error_code=CacheErrorCodeConstants.CACHE_CLIENT_NOT_FOUND, msg=f"无法获取缓存客户端: {cache_name}"
            )
        return client.pipeline(transaction=False)

    async def execute_pipeline(
        self,
        commands: list[tuple],
        cache_name: str = CacheNameEnum.DEFAULT.code,
    ) -> list[Any]:
        """使用 Pipeline 批量执行命令"""
        async with await self.pipeline(cache_name) as pipe:
            for cmd in commands:
                method_name = cmd[0]
                args = cmd[1:] if len(cmd) > 1 else ()
                method = getattr(pipe, method_name, None)
                if method is None:
                    logger.warning(f"【CacheManager】Pipeline 不支持的命令: {method_name}")
                    continue
                method(*args)
            results = await pipe.execute()
        return results

    async def close_connections(self) -> None:
        """关闭所有连接"""
        logger.info("【CacheManager】开始关闭连接...")

        for name in list(self._async_clients.keys()):
            client = self._async_clients.pop(name, None)
            if client:
                try:
                    await client.aclose()
                except Exception:
                    logger.error(f"【CacheManager】关闭异步客户端 [{name}] 失败")

        for name in list(self._async_pools.keys()):
            pool = self._async_pools.pop(name, None)
            if pool:
                try:
                    await pool.disconnect(inuse_connections=True)
                except Exception:
                    logger.error(f"【CacheManager】关闭连接池 [{name}] 失败")

        for name in list(self._sync_clients.keys()):
            client = self._sync_clients.pop(name, None)
            if client:
                try:
                    loop = asyncio.get_running_loop()
                    await loop.run_in_executor(None, client.close)
                except Exception:
                    logger.error(f"【CacheManager】关闭同步客户端 [{name}] 失败")

        self._initialized = False
        logger.info("【CacheManager】连接关闭完成")

    async def delete_pattern(self, pattern: str, cache_name: str = CacheNameEnum.DEFAULT.code) -> int:
        """删除匹配模式的键"""
        client = await self.get_async_client(cache_name)
        if not client:
            raise CacheConnectionError(
                error_code=CacheErrorCodeConstants.CACHE_CLIENT_NOT_FOUND,
                msg=f"无法获取缓存客户端: {cache_name}",
            )

        try:
            deleted = 0
            batch: list = []
            async for key in client.scan_iter(match=pattern, count=DEFAULT_CHUNK_SIZE):
                batch.append(key)
                if len(batch) >= DEFAULT_CHUNK_SIZE:
                    async with client.pipeline(transaction=False) as pipe:
                        pipe.delete(*batch)
                        results = await pipe.execute()
                        deleted += results[0] if results else 0
                    batch.clear()
            if batch:
                async with client.pipeline(transaction=False) as pipe:
                    pipe.delete(*batch)
                    results = await pipe.execute()
                    deleted += results[0] if results else 0
            return deleted
        except Exception:
            logger.error(f"【CacheManager】删除模式 '{pattern}' 的键失败")
            return 0
