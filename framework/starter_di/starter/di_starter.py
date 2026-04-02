from pathlib import Path

from fastapi import FastAPI
from loguru import logger

from framework.common.config.env_loader import EnvLoader
from framework.starter_di.config.di_config_builder import DiConfigBuilder
from framework.starter_di.starter.di_bootstrap import DiBootstrap
from server.config.app_settings import AppSettings


class DiStarter:
    """DI 系统启动器"""

    def __init__(self, di_bootstrap: DiBootstrap):
        self._di_bootstrap = di_bootstrap

    async def initialize(
            self,
            project_root: Path | None = None,
            app: FastAPI | None = None,
    ) -> DiBootstrap:
        """初始化 DI 系统"""
        logger.info("【DI系统】开始初始化DI系统...")

        app_config = EnvLoader.get_config(AppSettings)
        is_dev = app_config.env == "dev"
        logger.debug(f"【DI系统】应用环境: {app_config.env}")

        di_config = DiConfigBuilder._get_config()

        self._di_bootstrap.configure(
            project_root=project_root or Path.cwd(),
            app_config=app_config,
            di_config=di_config,
            profiles=["dev"] if is_dev else ["prod"],
        )

        await self._di_bootstrap.initialize(app=app)

        logger.info("【DI系统】DI系统初始化完成")
        return self._di_bootstrap
