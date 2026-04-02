from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.registry.error_code_decorator import error_code


@error_code
class DiErrorCodeConstants:
    """
    依赖注入模块错误码常量

    错误码段: 1_013_000 - 1_013_999
    """

    DI_ERROR = ErrorCode(1_013_000, msg="依赖注入异常", message_key="di.error")

    # 容器 & 初始化相关
    DI_CONTEXT_NOT_INITIALIZED = ErrorCode(
        1_013_001, msg="ApplicationContext 未初始化", message_key="di.context_not_initialized"
    )
    DI_CONTAINER_NOT_INITIALIZED = ErrorCode(
        1_013_002, msg="InjectorContainer 未初始化", message_key="di.container_not_initialized"
    )
    DI_INJECTOR_NOT_INITIALIZED = ErrorCode(
        1_013_003, msg="注入器尚未初始化", message_key="di.injector_not_initialized"
    )
    DI_SYSTEM_NOT_INITIALIZED = ErrorCode(1_013_004, msg="DI系统尚未初始化", message_key="di.system_not_initialized")

    # 注入相关
    DI_INJECT_FAILED = ErrorCode(1_013_011, msg="依赖注入失败", message_key="di.inject_failed")
    DI_INVALID_TYPE_ANNOTATION = ErrorCode(1_013_012, msg="类型注解无效", message_key="di.invalid_type_annotation")
    DI_MISSING_TYPE_ANNOTATION = ErrorCode(1_013_013, msg="缺少类型注解", message_key="di.missing_type_annotation")
    DI_SERVICE_INJECT_FAILED = ErrorCode(1_013_014, msg="服务注入失败", message_key="di.service_inject_failed")

    # 组件注册相关
    DI_DUPLICATE_REGISTRATION = ErrorCode(1_013_021, msg="接口重复注册", message_key="di.duplicate_registration")
    DI_CIRCULAR_DEPENDENCY = ErrorCode(1_013_022, msg="检测到循环依赖", message_key="di.circular_dependency")

    # 状态管理相关
    DI_STATE_MANAGER_NOT_INJECTED = ErrorCode(
        1_013_031, msg="StateManager 未注入", message_key="di.state_manager_not_injected"
    )
    DI_STATE_MANAGER_NOT_READY = ErrorCode(
        1_013_032, msg="StateManager 未就绪", message_key="di.state_manager_not_ready"
    )

    # 配置注入相关
    DI_CONFIG_NOT_FOUND = ErrorCode(1_013_041, msg="必需的配置项未找到", message_key="di.config_not_found")

    # 生命周期相关
    DI_ASYNC_POST_CONSTRUCT = ErrorCode(
        1_013_051, msg="不支持异步 post_construct 方法", message_key="di.async_post_construct"
    )

    DI_BEAN_NOT_FOUND = ErrorCode(1_013_061, msg="Bean 未在 DI 容器中注册", message_key="di.bean_not_found")
