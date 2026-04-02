from redis import Redis
from redis.asyncio import Redis as AsyncRedis

from framework.starter_di.core.state.state_key import StateKey
from framework.starter_di.enum.state_type import StateType

CACHE_CLIENT_KEY = StateKey[AsyncRedis]("cache_async_client", StateType.CACHE, description="默认的异步缓存客户端")

CACHE_SYNC_CLIENT_KEY = StateKey[Redis]("cache_sync_client", StateType.CACHE, description="默认的同步缓存客户端")

TAG_MANAGER_KEY = StateKey("tag_manager", StateType.CACHE, description="标签管理器")

LOCAL_CACHE_KEY = StateKey("local_cache", StateType.CACHE, description="本地缓存")

CACHE_WARMER_KEY = StateKey("cache_warmer", StateType.CACHE, description="缓存预热器")
