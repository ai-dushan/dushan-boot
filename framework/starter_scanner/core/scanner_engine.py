"""
扫描引擎 — 基于文件系统的组件自动发现。

职责：递归扫描 base_packages 路径，导入 .py 文件，注册带 __component_metadata__ 的类
依赖：ScannerConfig / ScannerRegistry / PathFilter
被调用：server/bootstrap/steps/scanner_step.py
"""

import importlib
import inspect
import sys
import threading
import time
import typing
from pathlib import Path
from typing import Any

from loguru import logger

from framework.starter_di.decorators.components import Inject
from framework.starter_scanner.config.constants import ScannerConstants
from framework.starter_scanner.config.scanner_config import ScannerConfig
from framework.starter_scanner.core.scanner_registry import ScannerRegistry
from framework.starter_scanner.exception.scanner_error_codes import ScannerErrorCodes
from framework.starter_scanner.exception.scanner_exception import ScannerException
from framework.starter_scanner.filter.path_filter import PathFilter


class ScannerEngine:
    """扫描引擎核心实现（轻量同步版）"""

    def __init__(self, config: ScannerConfig):
        self.config = config
        self.path_filter = PathFilter(config)
        self._scanned_paths: set[str] = set()
        self._scanned_modules: set[str] = set()
        self._import_lock = threading.Lock()

    @property
    def scanned_files_count(self) -> int:
        """已扫描文件数"""
        return len(self._scanned_paths)

    @property
    def scanned_modules_count(self) -> int:
        """已扫描模块数"""
        return len(self._scanned_modules)

    async def scan(self) -> None:
        """执行扫描"""
        if self.config.explicit_registration:
            logger.info("【Scanner】显式注册模式已启用，跳过自动扫描")
            return

        if not self.config.enabled:
            return

        start_time = time.time()

        for base_package in self.config.base_packages:
            package_path = Path(base_package)
            if not package_path.exists():
                logger.warning(f"【Scanner】扫描路径不存在: {base_package}")
                continue
            self._scan_package(package_path)

        ScannerRegistry.process_pending()

        scan_duration = time.time() - start_time
        if self.config.scan_timeout > 0 and scan_duration > self.config.scan_timeout:
            raise ScannerException(
                error_code=ScannerErrorCodes.SCANNER_TIMEOUT,
                msg=f"扫描操作超时，超过 {self.config.scan_timeout} 秒 (实际: {scan_duration:.2f}s)",
            )

        component_count = len(ScannerRegistry.get_components())
        logger.info(
            f"【Scanner】扫描完成: {self.scanned_files_count} 文件, "
            f"{self.scanned_modules_count} 模块, "
            f"{component_count} 组件, "
            f"耗时 {scan_duration * 1000:.0f}ms"
        )

    def _scan_package(self, package_path: Path) -> None:
        """扫描包路径"""
        py_files = []
        for pattern in self.config.include_patterns:
            if self.config.recursive:
                py_files.extend(package_path.glob(pattern))
            else:
                py_files.extend(package_path.glob(pattern.split("/")[-1]))

        py_files = [f for f in py_files if self.path_filter.accept(f)]

        for file_path in py_files:
            self._import_and_scan_file(file_path)

    def _import_and_scan_file(self, file_path: Path) -> None:
        """导入并扫描文件"""
        abs_path_str = str(file_path.absolute())

        for third_party_path in ScannerConstants.THIRD_PARTY_PATHS:
            if third_party_path in abs_path_str:
                return

        if abs_path_str in self._scanned_paths:
            return
        self._scanned_paths.add(abs_path_str)

        try:
            with self._import_lock:
                source_root, module_name = self._resolve_module_info(file_path)
                if not module_name or module_name in self._scanned_modules:
                    return

                if not self._is_safe_module(module_name):
                    logger.warning(f"【Scanner】跳过不安全模块: {module_name}")
                    return

                module = self._load_module(source_root, module_name)
                if module:
                    self._scan_module(module)

        except ScannerException:
            raise
        except Exception as e:
            logger.error(
                f"【Scanner】扫描文件失败 {file_path}: {type(e).__name__} - {e}"
            )

    def _is_safe_module(self, module_name: str) -> bool:
        """检查模块是否安全可导入"""
        dangerous_chars = ["..", ";", "&", "|", ">", "<", "$", "`", "\\"]
        for char in dangerous_chars:
            if char in module_name:
                raise ScannerException(
                    error_code=ScannerErrorCodes.SCANNER_SECURITY_ERROR,
                    msg=f"模块名称包含危险字符: {module_name}",
                )

        if module_name in sys.builtin_module_names:
            return False

        loaded_module = sys.modules.get(module_name)
        if loaded_module is not None:
            module_file = getattr(loaded_module, "__file__", None)
            if module_file is None:
                return False

        return True

    def _resolve_module_info(self, file_path: Path) -> tuple[Path | None, str | None]:
        """从文件路径解析出源码根目录和模块全名"""
        abs_file_path = file_path.absolute()

        current = abs_file_path.parent
        while current.parent != current:
            if (current / ".git").exists():
                try:
                    rel_path = abs_file_path.relative_to(current)
                    module_name = ".".join(rel_path.with_suffix("").parts)
                    return current, module_name
                except ValueError:
                    pass
            current = current.parent

        for p in sys.path:
            abs_p = Path(p).absolute()
            try:
                rel_path = abs_file_path.relative_to(abs_p)
                module_name = ".".join(rel_path.with_suffix("").parts)
                return abs_p, module_name
            except ValueError:
                continue

        logger.warning(f"【Scanner】无法为文件确定模块信息: {file_path}")
        return None, None

    def _load_module(self, source_root: Path, module_name: str) -> Any | None:
        """加载模块，优先使用已加载的实例"""
        if module_name in sys.modules:
            self._scanned_modules.add(module_name)
            return sys.modules[module_name]

        path_to_add = str(source_root)
        added_to_path = False
        try:
            if path_to_add not in sys.path:
                sys.path.insert(0, path_to_add)
                added_to_path = True

            module = importlib.import_module(module_name)
            self._scanned_modules.add(module_name)
            return module

        except ImportError as e:
            raise ScannerException(
                error_code=ScannerErrorCodes.SCANNER_MODULE_IMPORT_ERROR,
                msg=f"无法导入模块 {module_name}: {e}",
            ) from e
        except Exception as e:
            logger.error(
                f"【Scanner】加载模块意外异常 {module_name}: {type(e).__name__} - {e}"
            )
            return None
        finally:
            if added_to_path and path_to_add in sys.path:
                sys.path.remove(path_to_add)

    def _scan_module(self, module: Any) -> None:
        """扫描模块中的组件并注册"""
        for name, obj in inspect.getmembers(module):
            if not inspect.isclass(obj) or not hasattr(
                obj, ScannerConstants.METADATA_KEY
            ):
                continue

            metadata = getattr(obj, ScannerConstants.METADATA_KEY)
            category = metadata.get(
                ScannerConstants.COMPONENT_TYPE_KEY,
                ScannerConstants.DEFAULT_COMPONENT_TYPE,
            )

            if (
                self.config.component_types
                and category not in self.config.component_types
            ):
                continue

            module_name = obj.__module__
            if self.config.include_modules and not any(
                module_name.startswith(m) for m in self.config.include_modules
            ):
                continue

            if any(module_name.startswith(m) for m in self.config.exclude_modules):
                continue

            ScannerRegistry.register_pending(obj)
            self._build_dependencies_for_class(obj)

    def _build_dependencies_for_class(self, cls: type) -> None:
        """为单个类构建依赖关系，并存入 ScannerRegistry"""
        try:
            init_hints = typing.get_type_hints(cls.__init__)
            init_sig = inspect.signature(cls.__init__)
            for param in init_sig.parameters.values():
                if param.name == "self":
                    continue
                dep_class = init_hints.get(param.name)
                if dep_class and dep_class is not typing.Any:
                    if hasattr(dep_class, "__origin__"):
                        origin_type = dep_class.__origin__
                        if origin_type is not typing.Any:
                            ScannerRegistry.add_dependency(cls, origin_type)
                    else:
                        ScannerRegistry.add_dependency(cls, dep_class)
        except (ValueError, TypeError, NameError):
            pass

        try:
            attr_hints = typing.get_type_hints(cls)
            for name, dep_class in attr_hints.items():
                attr_value = getattr(cls, name, None)
                if isinstance(attr_value, Inject):
                    if dep_class and dep_class is not typing.Any:
                        if hasattr(dep_class, "__origin__"):
                            origin_type = dep_class.__origin__
                            if origin_type is not typing.Any:
                                ScannerRegistry.add_dependency(cls, origin_type)
                        else:
                            ScannerRegistry.add_dependency(cls, dep_class)
        except (NameError, TypeError):
            pass

    def clear_cache(self) -> None:
        """清除扫描缓存"""
        self._scanned_paths.clear()
        self._scanned_modules.clear()
        ScannerRegistry.clear()
        logger.info("【Scanner】缓存已清除")
