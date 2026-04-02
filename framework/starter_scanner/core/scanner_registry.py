from typing import Any

from framework.starter_scanner.config.constants import ScannerConstants
from framework.starter_scanner.exception.scanner_error_codes import ScannerErrorCodes
from framework.starter_scanner.exception.scanner_exception import ScannerException


class ScannerRegistry:
    """扫描注册表，管理所有扫描到的组件及其依赖关系"""

    _pending_components: set[type[Any]] = set()
    _processed_components: set[type[Any]] = set()
    _components_by_module: dict[str, dict[str, list[type[Any]]]] = {}
    _dependency_graph: dict[type[Any], set[type[Any]]] = {}

    @classmethod
    def add_dependency(cls, dependent: type[Any], dependency: type[Any]) -> None:
        """添加依赖关系"""
        if dependent not in cls._dependency_graph:
            cls._dependency_graph[dependent] = set()
        cls._dependency_graph[dependent].add(dependency)

    @classmethod
    def get_dependency_graph(cls) -> dict[type[Any], set[type[Any]]]:
        """获取完整的依赖关系图"""
        return cls._dependency_graph

    @classmethod
    def register_pending(cls, component_class: type[Any]) -> None:
        """注册待处理的组件类"""
        cls._pending_components.add(component_class)

    @classmethod
    def process_pending(cls) -> None:
        """处理所有待注册的组件"""
        cls._check_circular_dependencies()

        for component in cls._pending_components:
            if component in cls._processed_components:
                continue

            metadata = getattr(component, ScannerConstants.METADATA_KEY, None)
            if not metadata:
                continue

            module = metadata.get(ScannerConstants.MODULE_KEY, ScannerConstants.DEFAULT_MODULE)
            component_type = metadata.get(ScannerConstants.COMPONENT_TYPE_KEY, ScannerConstants.DEFAULT_COMPONENT_TYPE)

            if module not in cls._components_by_module:
                cls._components_by_module[module] = {}

            if component_type not in cls._components_by_module[module]:
                cls._components_by_module[module][component_type] = []

            cls._components_by_module[module][component_type].append(component)
            cls._processed_components.add(component)

    @classmethod
    def _check_circular_dependencies(cls) -> None:
        """检查依赖图中是否存在循环依赖"""
        visited: dict[type[Any], bool] = {}
        path: list[type[Any]] = []

        def dfs(node: type[Any]) -> None:
            """深度优先搜索检测循环依赖"""
            if node in visited:
                if not visited[node]:
                    cycle_path = path + [node]
                    chain_str = " -> ".join([comp.__name__ for comp in cycle_path])
                    raise ScannerException(
                        error_code=ScannerErrorCodes.SCANNER_CIRCULAR_DEPENDENCY, msg=f"检测到循环依赖: {chain_str}"
                    )
                return

            visited[node] = False
            path.append(node)

            for dep in cls._dependency_graph.get(node, set()):
                dfs(dep)

            path.pop()
            visited[node] = True

        for node in cls._dependency_graph:
            if node not in visited:
                dfs(node)

    @classmethod
    def get_components(cls, module: str | None = None, component_type: str | None = None) -> list[Any] | list[type]:
        """获取组件，支持灵活查询"""
        cls.process_pending()

        results: list[type[Any]] = []

        modules_to_search = cls._components_by_module
        if module:
            if module in cls._components_by_module:
                modules_to_search = {module: cls._components_by_module[module]}
            else:
                return []

        for module_name, types in modules_to_search.items():
            if component_type:
                if component_type in types:
                    results.extend(types[component_type])
            else:
                for classes in types.values():
                    results.extend(classes)

        return results

    @classmethod
    def clear(cls) -> None:
        """清除注册表中的所有数据"""
        cls._pending_components.clear()
        cls._processed_components.clear()
        cls._components_by_module.clear()
        cls._dependency_graph.clear()
