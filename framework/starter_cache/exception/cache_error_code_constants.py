from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.registry.error_code_decorator import error_code


@error_code
class CacheErrorCodeConstants:
    """
    缓存模块错误码常量

    错误码段: 1001000 - 1001999
    """

    # 1001000: 基类默认错误码
    CACHE_ERROR = ErrorCode(1_001_000, msg="缓存模块异常", message_key="cache.error")

    # 1001001-1001010: 连接相关
    CACHE_NOT_INITIALIZED = ErrorCode(1_001_001, msg="缓存管理器尚未初始化", message_key="cache.not_initialized")
    CACHE_INIT_FAILED = ErrorCode(1_001_002, msg="缓存管理器初始化失败", message_key="cache.init_failed")
    CACHE_CLIENT_NOT_FOUND = ErrorCode(1_001_003, msg="无法获取缓存客户端", message_key="cache.client_not_found")
    CACHE_CONNECTION_FAILED = ErrorCode(1_001_004, msg="缓存连接失败", message_key="cache.connection_failed")

    # 1001011-1001020: 序列化相关
    CACHE_SERIALIZATION_FAILED = ErrorCode(1_001_011, msg="对象序列化失败", message_key="cache.serialization_failed")
    CACHE_DESERIALIZATION_FAILED = ErrorCode(
        1_001_012, msg="缓存数据反序列化失败", message_key="cache.deserialization_failed"
    )
    CACHE_PICKLE_DISABLED = ErrorCode(
        1_001_013, msg="PICKLE 序列化/反序列化已禁用", message_key="cache.pickle_disabled"
    )
    CACHE_UNSUPPORTED_SERIALIZER = ErrorCode(
        1_001_014, msg="不支持的序列化类型", message_key="cache.unsupported_serializer"
    )

    # 1001021-1001030: 配置相关
    CACHE_CONFIG_ERROR = ErrorCode(1_001_021, msg="缓存配置错误", message_key="cache.config_error")
    CACHE_INVALID_PREFIX = ErrorCode(1_001_022, msg="无效的缓存前缀", message_key="cache.invalid_prefix")
    CACHE_INVALID_TTL = ErrorCode(1_001_023, msg="TTL 值不能为负数", message_key="cache.invalid_ttl")

    # 1001031-1001040: 锁相关
    CACHE_LOCK_ACQUIRE_FAILED = ErrorCode(1_001_031, msg="无法获取分布式锁", message_key="cache.lock_acquire_failed")
    CACHE_LOCK_RELEASE_FAILED = ErrorCode(1_001_032, msg="释放分布式锁失败", message_key="cache.lock_release_failed")

    # 1001041-1001050: 操作相关
    CACHE_OPERATION_FAILED = ErrorCode(1_001_041, msg="缓存操作失败", message_key="cache.operation_failed")
    CACHE_DELETE_REQUIRES_PREFIX = ErrorCode(
        1_001_042, msg="模糊删除需要非空前缀", message_key="cache.delete_requires_prefix"
    )
    CACHE_PIPELINE_FAILED = ErrorCode(1_001_043, msg="Pipeline 执行失败", message_key="cache.pipeline_failed")

    # 1001051-1001060: 预热相关
    CACHE_WARMUP_MISSING_LOADER = ErrorCode(
        1_001_051, msg="预热任务缺少 loader 函数", message_key="cache.warmup_missing_loader"
    )
    CACHE_WARMUP_INVALID_LOADER = ErrorCode(
        1_001_052, msg="无效的 loader 路径", message_key="cache.warmup_invalid_loader"
    )
    CACHE_WARMUP_FAILED = ErrorCode(1_001_053, msg="缓存预热失败", message_key="cache.warmup_failed")

    # 1001061-1001070: 连接模式相关
    CACHE_SENTINEL_DISCOVERY_FAILED = ErrorCode(
        1_001_061, msg="Sentinel 主节点发现失败", message_key="cache.sentinel_discovery_failed"
    )
    CACHE_CLUSTER_CONNECT_FAILED = ErrorCode(
        1_001_062, msg="Cluster 集群连接失败", message_key="cache.cluster_connect_failed"
    )
    CACHE_UNSUPPORTED_MODE = ErrorCode(1_001_063, msg="不支持的 Redis 连接模式", message_key="cache.unsupported_mode")
