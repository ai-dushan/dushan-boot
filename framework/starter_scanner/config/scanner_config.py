"""
扫描器配置 — 控制扫描范围和行为。

职责：定义扫描路径、排除规则、模块过滤
被调用：ScannerEngine / ModuleSettingsIntegration
"""

from dataclasses import dataclass, field

from loguru import logger

from framework.starter_scanner.config.constants import ScannerConstants


@dataclass
class ScannerConfig:
    """扫描器配置"""

    enabled: bool = True
    base_packages: list[str] = field(default_factory=lambda: ScannerConstants.DEFAULT_BASE_PACKAGES.copy())

    explicit_registration: bool = False
    modules_enabled: list[str] = field(default_factory=list)

    recursive: bool = True

    include_patterns: list[str] = field(default_factory=lambda: ScannerConstants.DEFAULT_INCLUDE_PATTERNS.copy())
    exclude_patterns: list[str] = field(default_factory=lambda: ScannerConstants.DEFAULT_EXCLUDE_PATTERNS.copy())
    exclude_directories: list[str] = field(default_factory=lambda: ScannerConstants.DEFAULT_EXCLUDE_DIRS.copy())

    include_modules: list[str] = field(default_factory=list)
    exclude_modules: list[str] = field(default_factory=list)
    component_types: list[str] = field(default_factory=list)

    scan_timeout: int = 10
    debug_mode: bool = False

    def __post_init__(self):
        self.exclude_directories = [d.rstrip("/").rstrip("\\") for d in self.exclude_directories]
        self.base_packages = [p.replace(".", "/").replace("\\", "/") for p in self.base_packages]
        if self.modules_enabled:
            self.generate_module_scan_paths()

    def generate_module_scan_paths(self):
        """根据启用的模块生成扫描路径"""
        self.base_packages.extend(ScannerConstants.TOP_LEVEL_DIRS)

        for module_name in self.modules_enabled:
            self.base_packages.append(module_name)
            logger.debug(f"【Scanner】添加模块 {module_name} 到扫描路径")

        self.base_packages = list(dict.fromkeys(self.base_packages))
        logger.info(f"【Scanner】扫描路径: {self.base_packages}")
