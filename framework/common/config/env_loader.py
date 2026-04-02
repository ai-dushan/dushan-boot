"""
环境变量加载器 — 从 .env 文件加载配置到 os.environ。

职责：解析 .env / .env.{APP_ENV} 文件，注入 os.environ
被调用：app.py / starter_server.py / 各 Settings 类
"""

import os
from pathlib import Path
from typing import TypeVar

from pydantic_settings import BaseSettings

T = TypeVar("T", bound=BaseSettings)


class EnvLoader:
    """
    环境变量加载器。

    加载顺序：
        1. .env          ← 基础配置（所有环境共享）
        2. .env.{APP_ENV} ← 环境覆盖（dev/prod）
        3. os.environ     ← 系统环境变量（最高优先级，不被文件覆盖）

    用法::

        # 获取原始值
        EnvLoader.get("APP_PORT", "8080")

        # 获取强类型 Settings 对象
        settings = EnvLoader.get_config(AppSettings, base_dir="/path/to/project")
    """

    _loaded: bool = False
    _original_env_keys: set[str] | None = None

    @classmethod
    def load(cls, base_dir: str | None = None, app_env: str | None = None) -> None:
        """显式加载 .env 文件到 os.environ"""
        cls._load_env_files(base_dir, app_env)

    @classmethod
    def get(cls, key: str, default: str | None = None) -> str | None:
        """获取环境变量值"""
        if not cls._loaded:
            cls._load_env_files(None, None)
        return os.environ.get(key, default)

    @classmethod
    def get_int(cls, key: str, default: int = 0) -> int:
        """获取整数配置"""
        val = cls.get(key)
        try:
            return int(val) if val is not None else default
        except (ValueError, TypeError):
            return default

    @classmethod
    def get_bool(cls, key: str, default: bool = False) -> bool:
        """获取布尔配置"""
        val = cls.get(key)
        if val is None:
            return default
        return str(val).strip().lower() in ("true", "1", "yes", "on")

    @classmethod
    def get_config(
        cls,
        settings_cls: type[T],
        *,
        base_dir: str | None = None,
        app_env: str | None = None,
    ) -> T:
        """获取强类型 Pydantic Settings 对象"""
        cls._load_env_files(base_dir, app_env)
        return settings_cls()

    @classmethod
    def _load_env_files(cls, base_dir: str | None, app_env: str | None) -> None:
        """核心加载逻辑：解析 .env 文件，注入 os.environ"""
        if cls._loaded:
            return
        cls._loaded = True

        cwd = Path(base_dir) if base_dir else Path(os.getcwd())
        env = (
            (app_env or os.environ.get("APP_ENV") or os.environ.get("ENV") or "dev")
            .strip()
            .lower()
        )

        cls._original_env_keys = set(os.environ.keys())

        base_file = cwd / ".env"
        env_file = cwd / f".env.{env}"
        dev_fallback = cwd / ".env.dev"

        if base_file.exists():
            cls._inject_file(base_file, overwrite=False)

        target_env_file = (
            env_file
            if env_file.exists()
            else (dev_fallback if dev_fallback.exists() else None)
        )
        if target_env_file:
            cls._inject_file(target_env_file, overwrite=True)

    @classmethod
    def _inject_file(cls, file_path: Path, overwrite: bool) -> None:
        """注入单个文件的键值对"""
        env_vars = cls._parse_env_file(file_path)
        for k, v in env_vars.items():
            if k in cls._original_env_keys:
                continue
            if overwrite or k not in os.environ:
                os.environ[k] = v

    @staticmethod
    def _parse_env_file(path: Path) -> dict[str, str]:
        """解析 key=value 格式文件"""
        values: dict[str, str] = {}
        with path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip()
                if (v.startswith('"') and v.endswith('"')) or (
                    v.startswith("'") and v.endswith("'")
                ):
                    v = v[1:-1]
                values[k] = v
        return values
