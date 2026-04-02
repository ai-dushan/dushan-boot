from loguru import logger

from framework.starter_di.exception.di_error_code_constants import DiErrorCodeConstants
from framework.starter_di.exception.di_exception import DiRegistrationException


class CircularDependencyDetector:
    """循环依赖检测器"""

    def __init__(self):
        self.dependency_graph: dict[type, set[type]] = {}
        self.visiting: set[type] = set()
        self.visited: set[type] = set()

    def add_dependency(self, dependent: type, dependency: type):
        """添加依赖关系"""
        if dependent not in self.dependency_graph:
            self.dependency_graph[dependent] = set()
        self.dependency_graph[dependent].add(dependency)

    def detect_cycles(self) -> list[list[type]]:
        """检测所有循环依赖，返回循环路径列表"""
        cycles = []
        self.visited.clear()
        self.visiting.clear()

        for node in self.dependency_graph:
            if node not in self.visited:
                cycle = self._dfs_detect_cycle(node, [])
                if cycle:
                    cycles.append(cycle)

        return cycles

    def _dfs_detect_cycle(self, node: type, path: list[type]) -> list[type]:
        """深度优先搜索检测循环"""
        if node in self.visiting:
            if node in path:
                cycle_start = path.index(node)
                return path[cycle_start:] + [node]
            return []

        if node in self.visited:
            return []

        self.visiting.add(node)
        path.append(node)

        if node in self.dependency_graph:
            for dependency in self.dependency_graph[node]:
                cycle = self._dfs_detect_cycle(dependency, path)
                if cycle:
                    path.pop()
                    return cycle

        path.pop()
        self.visiting.discard(node)
        self.visited.add(node)
        return []

    def validate_no_cycles(self):
        """验证没有循环依赖，如有则抛出异常"""
        cycles = self.detect_cycles()
        if cycles:
            cycle_info = []
            for cycle in cycles:
                cycle_names = [cls.__name__ for cls in cycle]
                cycle_info.append(" -> ".join(cycle_names))

            error_msg = f"检测到循环依赖: {'; '.join(cycle_info)}"
            logger.warning(f"【CircularDependencyDetector】{error_msg}")
            raise DiRegistrationException(
                error_code=DiErrorCodeConstants.DI_CIRCULAR_DEPENDENCY,
                msg=error_msg,
            )

        logger.info("【CircularDependencyDetector】循环依赖检测通过")
