"""启动上下文 — 启动过程中需要共享的对象"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from fastapi import FastAPI

from server.config.app_settings import AppSettings


@dataclass(slots=True)
class AppBootstrapContext:
    """启动上下文"""

    app: FastAPI
    base_dir: Path
    settings: AppSettings

    di_bootstrap: object | None = None
    database_starter: object | None = None
    websocket_starter: object | None = None
