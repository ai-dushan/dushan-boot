from pathlib import Path

from framework.starter_scanner.config.scanner_config import ScannerConfig


class PathFilter:
    """路径过滤器，用于过滤扫描的文件路径"""

    def __init__(self, config: ScannerConfig):
        self.config = config
        self._exclude_dirs: set[str] = set(config.exclude_directories)

    def accept(self, file_path: Path) -> bool:
        """判断文件路径是否应该被接受"""
        if file_path.suffix != ".py":
            return False

        for part in file_path.parts:
            if part in self._exclude_dirs:
                return False

        for pattern in self.config.exclude_patterns:
            if file_path.match(pattern):
                return False

        return True

    def is_excluded_directory(self, dir_path: Path) -> bool:
        """判断目录是否被排除"""
        for part in dir_path.parts:
            if part in self._exclude_dirs:
                return True
        return False
