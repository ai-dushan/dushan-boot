import importlib
import inspect
from pathlib import Path

from injector import Module
from loguru import logger


class ModuleDiscoverer:
    """组件和 Provider 模块发现器"""

    PROVIDER_FILE_NAME = "Provider.py"
    PROVIDER_FILE_NAME_LOWER = "provider.py"

    @staticmethod
    def _path_to_module(file_path: Path, project_root: Path) -> str:
        relative_path = file_path.relative_to(project_root)
        return ".".join(relative_path.with_suffix("").parts)

    @staticmethod
    def discover(project_root: Path, scan_dirs: list[str]) -> tuple[list[str], list[Module]]:
        """在指定目录下递归查找所有组件和 Provider"""
        component_modules = set()
        provider_instances = []

        for scan_dir_str in scan_dirs:
            scan_dir = project_root / scan_dir_str
            if not scan_dir.is_dir():
                continue

            for file_path in scan_dir.rglob("*.py"):
                if file_path.name.startswith(("_", ".")) or "tests" in file_path.parts:
                    continue

                module_path = ModuleDiscoverer._path_to_module(file_path, project_root)

                if file_path.name in (ModuleDiscoverer.PROVIDER_FILE_NAME, ModuleDiscoverer.PROVIDER_FILE_NAME_LOWER):
                    try:
                        module = importlib.import_module(module_path)
                        for name, obj in inspect.getmembers(module, inspect.isclass):
                            if issubclass(obj, Module) and obj is not Module:
                                provider_instances.append(obj())
                    except (ImportError, AttributeError):
                        logger.error(f"【ModuleDiscoverer】加载 Provider 模块 {module_path} 失败")
                else:
                    component_modules.add(module_path)

        return list(component_modules), provider_instances
