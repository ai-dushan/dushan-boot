from framework.common.exception.core.error_code import ErrorCode
from framework.common.exception.registry.error_code_decorator import error_code


@error_code
class ScannerErrorCodes:
    """
    扫描器错误码常量

    错误码段: 1_018_000 - 1_018_999
    """

    # 基类默认错误码
    SCANNER_ERROR = ErrorCode(1_018_000, msg="扫描器异常", message_key="scanner.error")

    # 配置与组件
    SCANNER_CONFIG_ERROR = ErrorCode(1_018_001, msg="扫描器配置错误", message_key="scanner.config_error")
    SCANNER_MISSING_METADATA = ErrorCode(1_018_003, msg="组件缺少元数据", message_key="scanner.missing_metadata")

    # 扫描与导入
    SCANNER_MODULE_IMPORT_ERROR = ErrorCode(1_018_011, msg="模块导入失败", message_key="scanner.module_import_error")
    SCANNER_SECURITY_ERROR = ErrorCode(1_018_012, msg="检测到安全风险", message_key="scanner.security_error")
    SCANNER_TIMEOUT = ErrorCode(1_018_013, msg="扫描操作超时", message_key="scanner.timeout")

    # 依赖解析
    SCANNER_CIRCULAR_DEPENDENCY = ErrorCode(1_018_022, msg="检测到循环依赖", message_key="scanner.circular_dependency")
