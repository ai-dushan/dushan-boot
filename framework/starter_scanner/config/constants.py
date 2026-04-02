class ScannerConstants:
    """扫描器常量"""

    THIRD_PARTY_PATHS: set[str] = {"site-packages", ".venv"}

    DEFAULT_COMPONENT_TYPE = "default"
    BOOTSTRAP_COMPONENT_TYPE = "bootstrap"

    METADATA_KEY = "__component_metadata__"
    COMPONENT_TYPE_KEY = "component_type"
    NAME_KEY = "name"
    MODULE_KEY = "module"
    DETAILS_KEY = "details"
    SYSTEM_KEY = "system"

    DEFAULT_MODULE = "unknown"

    DEFAULT_BASE_PACKAGES: list[str] = ["app"]

    DEFAULT_EXCLUDE_DIRS: list[str] = ["venv", ".venv", ".git", "__pycache__", "tests", "test"]

    DEFAULT_INCLUDE_PATTERNS: list[str] = ["**/*.py"]

    DEFAULT_EXCLUDE_PATTERNS: list[str] = [
        "**/__pycache__/**",
        "**/*.pyc",
        "**/tests/**",
    ]

    TOP_LEVEL_DIRS: list[str] = ["framework", "server"]


class AsyncConstants:
    """异步操作相关常量"""

    BATCH_SIZE = 50
    DEFAULT_THREAD_POOL_SIZE = 4
