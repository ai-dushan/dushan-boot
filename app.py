"""
渡山 Boot (DuShan Boot) — 统一启动入口。

配置加载顺序:
    1. .env          ← 基础配置（所有环境共享）
    2. .env.{ENV}    ← 环境特定配置（覆盖基础配置）

启动方式:
    python app.py                     # 默认 uvicorn + dev
    python app.py --server granian    # granian 引擎
    APP_ENV=prod python app.py        # 生产环境
"""

import os
import subprocess
import sys
from pathlib import Path

from framework.common.config.env_loader import EnvLoader
from server.config.app_settings import AppSettings

BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

_APP_MODULE = "server.starter_server:app"


def _parse_server_engine() -> str:
    """从命令行参数或环境变量解析启动引擎"""
    import argparse

    parser = argparse.ArgumentParser(description="渡山 Boot — 启动服务")
    parser.add_argument(
        "--server",
        choices=["uvicorn", "granian"],
        default=os.getenv("APP_SERVER", "uvicorn").lower(),
        help="选择启动引擎（默认 uvicorn）",
    )
    return parser.parse_args().server


def _build_uvicorn_cmd(host: str, port: int, reload: bool) -> list[str]:
    """构建 uvicorn 命令"""
    cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        _APP_MODULE,
        "--host",
        host,
        "--port",
        str(port),
    ]
    if reload:
        cmd.extend(["--reload", "--reload-exclude", "*.log"])
    return cmd


def _build_granian_cmd(host: str, port: int, reload: bool) -> list[str]:
    """构建 granian 命令"""
    cmd = [
        sys.executable,
        "-m",
        "granian",
        "--interface",
        "asgi",
        _APP_MODULE,
        "--host",
        host,
        "--port",
        str(port),
    ]
    if reload:
        cmd.append("--reload")
    return cmd


def run_server() -> None:
    """统一启动入口"""
    engine = _parse_server_engine()
    app_cfg = EnvLoader.get_config(AppSettings, base_dir=str(BASE_DIR))

    host = app_cfg.host
    port = app_cfg.port
    reload = app_cfg.reload
    app_env = os.environ.get("APP_ENV", "dev")

    print(f"\n{'=' * 40}")
    print(f"  渡山 Boot v{app_cfg.version}")
    print(f"  环境: {app_env}  引擎: {engine}")
    print(f"  地址: http://{host}:{port}")
    print(f"  热重载: {reload}")
    print(f"{'=' * 40}\n")

    cmd = _build_granian_cmd(host, port, reload) if engine == "granian" else _build_uvicorn_cmd(host, port, reload)

    try:
        subprocess.run(cmd, check=True)
    except FileNotFoundError as e:
        print(f"启动失败：{e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("服务已停止")


if __name__ == "__main__":
    run_server()
