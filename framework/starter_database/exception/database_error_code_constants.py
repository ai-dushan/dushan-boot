from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.registry.error_code_decorator import error_code


@error_code
class DatabaseErrorCodeConstants:
    """
    数据库模块错误码常量

    错误码段: 1_012_000 - 1_012_999
    """

    DATABASE_ERROR = ErrorCode(1_012_000, msg="数据库异常", message_key="database.error")

    # 连接 & 配置相关
    DATABASE_URL_REQUIRED = ErrorCode(1_012_001, msg="数据库 URL 未配置", message_key="database.url_required")
    DATABASE_CONNECTION_FAILED = ErrorCode(1_012_002, msg="数据库连接失败", message_key="database.connection_failed")
    DATABASE_DATASOURCE_CREATE_FAILED = ErrorCode(
        1_012_003, msg="创建数据源失败", message_key="database.datasource_create_failed"
    )
    DATABASE_INIT_FAILED = ErrorCode(1_012_004, msg="数据库初始化失败", message_key="database.init_failed")

    # 会话 & 事务相关
    DATABASE_SESSION_NOT_INITIALIZED = ErrorCode(
        1_012_011, msg="会话提供者未初始化", message_key="database.session_not_initialized"
    )
    DATABASE_NO_ACTIVE_TRANSACTION = ErrorCode(
        1_012_012, msg="无活跃事务，请使用 @transactional", message_key="database.no_active_transaction"
    )

    # ID 生成相关
    DATABASE_SNOWFLAKE_INVALID_MACHINE_ID = ErrorCode(
        1_012_021, msg="machine_id 超出有效范围 (0-31)", message_key="database.snowflake_invalid_machine_id"
    )
    DATABASE_SNOWFLAKE_CLOCK_BACKWARDS = ErrorCode(
        1_012_023, msg="系统时钟回退，拒绝生成 ID", message_key="database.snowflake_clock_backwards"
    )

    # 健康监控相关
    DATABASE_HEALTH_CHECK_FAILED = ErrorCode(
        1_012_031, msg="数据库健康检查失败", message_key="database.health_check_failed"
    )
    DATABASE_SLAVE_UNAVAILABLE = ErrorCode(1_012_032, msg="从库不可用", message_key="database.slave_unavailable")
